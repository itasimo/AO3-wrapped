// AO3 Wrapped - Node.js Version
// Collects reading history from AO3 and generates statistics
// Requirements: node-fetch, cheerio, cli-progress, js-yaml

const fetch = require('node-fetch');
const cheerio = require('cheerio');
const fs = require('fs');
const path = require('path');
const { promisify } = require('util');
const cliProgress = require('cli-progress');
const yaml = require('js-yaml');
const sleep = promisify(setTimeout);

// ============================================================================
// CONFIGURATION LOADING AND VALIDATION
// ============================================================================

// Load configuration from YAML file
let config;
try {
  const configPath = path.join(__dirname, 'config.yaml');
  const fileContents = fs.readFileSync(configPath, 'utf8');
  config = yaml.load(fileContents);
  console.log('✓ Configuration loaded from config.yaml\n');
} catch (err) {
  console.error('❌ Error loading config.yaml');
  console.error('   Please copy config.example.yaml to config.yaml and fill in your details.');
  console.error('   Error:', err.message);
  process.exit(1);
}

// Validate required configuration
if (!config.username || config.username === 'YOUR_AO3_USERNAME') {
  console.error('❌ Please set your AO3 username in config.yaml');
  process.exit(1);
}
if (!config.cookies || !config.cookies._otwarchive_session || config.cookies._otwarchive_session === 'YOUR_OTWARCHIVE_SESSION_COOKIE') {
  console.error('❌ Please set your AO3 cookies in config.yaml');
  console.error('   See README.md for instructions on how to get your cookies.');
  process.exit(1);
}

// ============================================================================
// DATA STRUCTURES
// ============================================================================

/**
 * Represents a fanfiction work from AO3
 */
class Fic {
  constructor(link, title, rating, authors, fandoms, language, relationships, characters, freeforms, words) {
    this.link = link;
    this.title = title;
    this.rating = rating;
    this.authors = authors;
    this.fandoms = fandoms;
    this.relationships = relationships;
    this.characters = characters;
    this.freeforms = freeforms;
    this.language = language;
    this.words = words;
  }
}

// ============================================================================
// WEB SCRAPING FUNCTIONS
// ============================================================================

/**
 * Fetches HTML from an AO3 page with retry logic
 * @param {string} pageUrl - The URL to fetch
 * @param {Object} cookies - Cookie object containing authentication cookies
 * @returns {Promise<string>} HTML content of the page
 */
async function getPageHtml(pageUrl, cookies) {
  const cookieString = Object.entries(cookies)
    .map(([name, value]) => `${name}=${value}`)
    .join('; ');

  const headers = {
    'Cookie': cookieString,
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36'
  };

  let tries = 0;
  
  while (true) {
    try {
      const response = await fetch(pageUrl, { headers });
      const html = await response.text();
      
      if (html.includes("SSL handshake failed") || html.includes("Cloudflare") || html.includes("Retry later")) {
        throw new Error("Error page returned by AO3.");
      }
      
      return html;
    } catch (error) {
      console.log(`Blocked by AO3, retrying after two minutes. Error: ${error.message}`);
      await sleep(120000); // 2 minutes
      tries++;
      
      if (tries >= 3) {
        throw new Error("Could not load page after three tries.");
      }
    }
  }
}

/**
 * Parses HTML of a work element and creates a Fic object
 * @param {string} workHtml - HTML string of a single work element
 * @returns {Fic} Parsed fic object with all metadata
 */
function createFic(workHtml) {
  const $ = cheerio.load(workHtml);
  
  const heading = $("h4.heading");
  const link = "archiveofourown.org" + heading.find('a').attr('href');
  const title = heading.find('a').text();
  
  const rating = $("a.help.symbol.question.modal.modal-attached[title='Symbols key']").text();
  
  let authors = [];
  const authorsList = $("a[rel='author']");
  if (authorsList.length > 0) {
    authorsList.each((i, el) => {
      authors.push($(el).text());
    });
  } else {
    authors.push('Anonymous');
  }
  
  let fandoms = [];
  const fandomsList = $("h5.fandoms.heading a.tag");
  fandomsList.each((i, el) => {
    fandoms.push($(el).text());
  });
  
  let relationships = [];
  const relationshipsList = $("li.relationships");
  relationshipsList.each((i, el) => {
    relationships.push($(el).text().replace(/\n/g, ''));
  });
  
  let characters = [];
  const charactersList = $("li.characters");
  charactersList.each((i, el) => {
    characters.push($(el).text().replace(/\n/g, ''));
  });
  
  let freeforms = [];
  const freeformsList = $("li.freeforms");
  freeformsList.each((i, el) => {
    freeforms.push($(el).text().replace(/\n/g, ''));
  });
  
  let words = 0;
  try {
    const wordsText = $("dd.words").text().replace(/,/g, '');
    words = parseInt(wordsText);
  } catch (error) {
    console.log(`Words for fic: ${link} not counted due to processing error.`);
  }
  
  const language = $("dd.language").text() || "";
  
  return new Fic(link, title, rating, authors, fandoms, language, relationships, characters, freeforms, words);
}

// ============================================================================
// STATISTICS FUNCTIONS
// ============================================================================

/**
 * Finds the top N most common items in an array
 * @param {Array} items - Array of items to count
 * @param {number} num - Number of top items to return
 * @returns {Array<[string, number]>} Array of [item, count] tuples sorted by count
 */
function findTop(items, num) {
  const counter = {};
  items.forEach(item => {
    counter[item] = (counter[item] || 0) + 1;
  });
  
  const sorted = Object.entries(counter)
    .sort((a, b) => b[1] - a[1])
    .slice(0, num);
  
  return sorted;
}

/**
 * Finds top authors, excluding anonymous and orphaned accounts
 * @param {Array<Fic>} fics - Array of fic objects
 * @param {number} num - Number of top authors to return
 * @returns {Array<[string, number]>} Array of [author, count] tuples
 */
function findTopAuthors(fics, num) {
  const allAuthors = fics.flatMap(fic => fic.authors);
  const filtered = allAuthors.filter(author => 
    !['orphan_account', 'Anonymous'].includes(author)
  );
  return findTop(filtered, num);
}

/**
 * Formats a number with thousand separators
 * @param {number} num - Number to format
 * @returns {string} Formatted number string (e.g., "1,234,567")
 */
function formatNumber(num) {
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// ============================================================================
// MAIN EXECUTION
// ============================================================================

async function main() {
  console.log("Starting AO3 Wrapped...");
  console.log("=".repeat(50));
  
  // Create output directory
  const outputDir = 'ao3_wrapped_output';
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir);
  }
  
  // Get history pages
  let fics = [];
  let currentPage = config.startPage;
  let isDone = false;
  
  const baseUrl = `https://archiveofourown.org/users/${config.username}/readings`;
  
  // ========================================================================
  // STEP 1: Determine total number of pages
  // ========================================================================
  
  console.log('\nFetching history pages...');
  const firstPageHtml = await getPageHtml(`${baseUrl}?page=1`, config.cookies);
  const $first = cheerio.load(firstPageHtml);
  
  let numPages = 1;
  const pagination = $first("ol.pagination.actions");
  if (pagination.length > 0) {
    const pageItems = pagination.find('li');
    if (pageItems.length > 1) {
      numPages = parseInt(pageItems.eq(pageItems.length - 2).text());
    }
  }
  
  console.log(`Found ${numPages} pages of history`);
  
  // Determine if we need to process all pages based on the oldest fic on page 1
  const firstPageWorks = $first("h4.viewed.heading");
  let oldestYearOnFirstPage = config.wrappedYear;
  if (firstPageWorks.length > 0) {
    const lastVisit = firstPageWorks.last().text();
    const yearMatch = lastVisit.match(/\d{4}/);
    if (yearMatch) {
      oldestYearOnFirstPage = parseInt(yearMatch[0]);
    }
  }
  
  if (oldestYearOnFirstPage < config.wrappedYear) {
    console.log(`⚠ Already seeing ${oldestYearOnFirstPage} fics on page 1.`);
    console.log(`  Will stop early when we pass ${config.wrappedYear}.\n`);
  } else {
    console.log(`  All fics on page 1 are from ${config.wrappedYear}.\n`);
  }
  
  // ========================================================================
  // STEP 2: Process all history pages in batches
  // ========================================================================
  
  // Create progress bar with time tracking
  const progressBar = new cliProgress.SingleBar({
    format: 'Progress |{bar}| {percentage}% | Page {value}/{total} | Fics: {fics} | Year: {currentYear} | ETA: {eta_formatted}',
    barCompleteChar: '\u2588',
    barIncompleteChar: '\u2591',
    hideCursor: true
  });
  
  let currentYearInProgress = config.wrappedYear;
  const startTime = Date.now();
  progressBar.start(numPages, 0, { fics: 0, currentYear: currentYearInProgress, eta_formatted: 'calculating...' });
  
  // Process pages in batches to improve performance
  while (!isDone && currentPage <= numPages) {
    // Determine batch of pages to fetch
    const batchPages = [];
    for (let i = 0; i < config.batchSize && currentPage + i <= numPages; i++) {
      batchPages.push(currentPage + i);
    }
    
    // Fetch all pages in this batch simultaneously for speed
    const fetchPromises = batchPages.map(pageNum => 
      getPageHtml(`${baseUrl}?page=${pageNum}`, config.cookies)
        .then(html => ({ pageNum, html }))
    );
    
    const batchResults = await Promise.all(fetchPromises);
    
    // Process each page result in order of page number
    for (const { pageNum, html } of batchResults.sort((a, b) => a.pageNum - b.pageNum)) {
      if (isDone) break;
      
      const $page = cheerio.load(html);
      const workElements = $page("li[role='article']");
      const visitInfo = $page("h4.viewed.heading");
      
      let oldestYearOnPage = config.wrappedYear;
      
      for (let i = 0; i < workElements.length; i++) {
        const work = workElements.eq(i);
        const visit = visitInfo.eq(i);
        
        if (!visit.length) continue;
        
        const visitText = visit.text();
        
        // Skip works that are marked for later, deleted, or mysterious
        if (visitText.includes("Marked for Later") || 
            visitText.includes("Deleted work") || 
            work.text().includes("Mystery Work")) {
          continue;
        }
        
        // Extract year from visit date (optimization to avoid parsing full fic data)
        const yearMatch = visitText.match(/\d{4}/);
        if (!yearMatch) continue;
        
        const yearLastViewed = parseInt(yearMatch[0]);
        
        // Track the oldest year encountered on this page for progress display
        if (yearLastViewed < oldestYearOnPage) {
          oldestYearOnPage = yearLastViewed;
        }
        
        // Early termination if we've gone past the target year
        if (yearLastViewed < config.wrappedYear) {
          isDone = true;
          break;
        }
        
        // Skip future years
        if (yearLastViewed > config.wrappedYear) {
          continue;
        }
        
        // Check user-defined exclusions for fics from the target year
        const workTitle = work.find("h4.heading a").text();
        const shouldExcludeTitle = config.ficsToExclude.some(
          title => title.toLowerCase() === workTitle.toLowerCase()
        );
        
        if (shouldExcludeTitle) continue;
        
        let workAuthors = [];
        const authorLinks = work.find("a[rel='author']");
        if (authorLinks.length > 0) {
          authorLinks.each((j, el) => {
            workAuthors.push($page(el).text());
          });
        } else {
          workAuthors.push('Anonymous');
        }
        
        const shouldExcludeAuthor = config.authorsToExclude.some(
          author => workAuthors.includes(author)
        );
        
        if (shouldExcludeAuthor) continue;
        
        // Only parse full fic data if we're keeping it
        const fic = createFic(work.html());
        fics.push(fic);
      }
      
      // Update progress bar with current year info and ETA
      currentYearInProgress = oldestYearOnPage;
      const elapsed = (Date.now() - startTime) / 1000; // seconds
      const pagesProcessed = pageNum;
      const pagesRemaining = numPages - pagesProcessed;
      const avgTimePerPage = elapsed / pagesProcessed;
      const etaSeconds = Math.round(avgTimePerPage * pagesRemaining);
      
      let etaFormatted = 'done';
      if (etaSeconds > 0) {
        const mins = Math.floor(etaSeconds / 60);
        const secs = etaSeconds % 60;
        etaFormatted = mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
      }
      
      progressBar.update(pageNum, { 
        fics: fics.length, 
        currentYear: oldestYearOnPage,
        eta_formatted: etaFormatted
      });
    }
    
    currentPage += config.batchSize;
    
    // Delay between batches (respectful rate limiting)
    if (currentPage <= numPages && !isDone) {
      await sleep(config.batchDelay);
    }
  }
  
  progressBar.stop();
  
  console.log(`\n\n✓ Collected ${fics.length} fics from ${config.wrappedYear}`);
  
  if (fics.length === 0) {
    console.log("No fics found for the specified year!");
    return;
  }
  
  // ========================================================================
  // STEP 3: Calculate statistics from collected fics
  // ========================================================================
  
  // Process data
  console.log('\nProcessing statistics...');
  const totalFics = fics.length;
  const totalWords = fics.reduce((sum, fic) => sum + fic.words, 0);
  const longestFic = fics.reduce((longest, fic) => 
    fic.words > longest.words ? fic : longest
  );
  
  const top5Authors = findTopAuthors(fics, 5);
  const favCharacters = findTop(fics.flatMap(fic => fic.characters), 2);
  const top3Fandoms = findTop(fics.flatMap(fic => fic.fandoms), 3);
  const top5Tags = findTop(fics.flatMap(fic => fic.freeforms), 5);
  const favRating = findTop(fics.map(fic => fic.rating), 3);
  const favShips = findTop(fics.flatMap(fic => fic.relationships), 10);
  
  const sortedByWords = [...fics].sort((a, b) => b.words - a.words);
  const longest5Fics = sortedByWords.slice(0, 5).map(fic => ({
    title: fic.title,
    words: fic.words
  }));
  
  // ========================================================================
  // STEP 4: Display results
  // ========================================================================
  
  console.log("\n" + "=".repeat(50));
  console.log("=== AO3 WRAPPED RESULTS ===");
  console.log("=".repeat(50));
  console.log(`\nTotal Fics: ${formatNumber(totalFics)}`);
  console.log(`Total Words: ${formatNumber(totalWords)}`);
  console.log(`\nTop 5 Authors:`);
  top5Authors.forEach(([author, count], i) => 
    console.log(`  ${i + 1}. ${author} (${count} fics)`)
  );
  console.log(`\nTop 3 Fandoms:`);
  top3Fandoms.forEach(([fandom, count], i) => 
    console.log(`  ${i + 1}. ${fandom} (${count} fics)`)
  );
  console.log(`\nFavorite Rating: ${favRating.length > 0 ? favRating[0][0] : 'N/A'}`);
  console.log(`\nTop 5 Ships:`);
  favShips.slice(0, 5).forEach(([ship, count], i) => 
    console.log(`  ${i + 1}. ${ship} (${count} fics)`)
  );
  
  // ========================================================================
  // STEP 5: Save data to JSON file
  // ========================================================================
  
  // Save data as JSON for reference
  const resultData = {
    totalFics,
    totalWords,
    longestFic: {
      title: longestFic.title,
      authors: longestFic.authors,
      words: longestFic.words
    },
    top5Authors,
    favCharacters,
    top3Fandoms,
    top5Tags,
    favRating,
    favShips,
    longest5Fics,
    year: config.wrappedYear
  };
  
  fs.writeFileSync(
    path.join(outputDir, 'ao3_wrapped_data.json'),
    JSON.stringify(resultData, null, 2)
  );
  
  console.log(`\n✓ Data saved to ${outputDir}/ao3_wrapped_data.json`);
  
  // ========================================================================
  // STEP 6: Display instructions for image generation
  // ========================================================================
  
  // Image generation instructions
  console.log('\n' + '='.repeat(50));
  console.log('To generate wrapped images:');
  console.log('='.repeat(50));
  console.log('\n1. Install Python 3 and dependencies:');
  console.log('   pip install pillow unidecode\n');
  console.log('2. Run the Python image generator:');
  console.log('   python assets/generate_images_from_json.py\n');
  console.log('This will create 4 wrapped images in the ao3_wrapped_output folder.');
  
  console.log('\n' + '='.repeat(50));
  console.log('Data Collection Complete!');
  console.log('='.repeat(50));
}

// Run the script
main().catch(console.error);