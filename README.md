# AO3 Wrapped - Node.js Version

Generate beautiful wrapped-style statistics for your Archive of Our Own (AO3) reading history!

This is a standalone Node.js implementation inspired by the [original AO3 Wrapped Google Colab project](https://www.reddit.com/r/AO3/comments/1h6xlic/ao3_wrapped/) by [@kyucultures](https://x.com/kyucultures) ([soupbanana](https://github.com/soupbanana) on GitHub). This version runs locally on your computer, giving you more control and privacy over your data.

## Features

- 📊 **Progress Bar**: Real-time progress tracking during data collection with ETA
- 📈 **Detailed Statistics**: 
  - Total fics and words read
  - Favorite authors, fandoms, and ships
  - Top tags and ratings
  - Longest reads and favorite characters
- 💾 **JSON Export**: All data saved for further analysis
- 🎨 **Beautiful Graphics**: Generate 4 stunning wrapped-style images using the included Python script
- 🔒 **Privacy First**: Runs entirely on your computer, no data sent to third parties
- ⚡ **Batch Processing**: Fetches multiple pages simultaneously for faster results
- 🎯 **Smart Rate Limiting**: Respects AO3's servers with configurable delays

## Prerequisites

- Node.js (v14 or higher)
- npm or yarn
- Python 3 with PIL/Pillow for image generation (required)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
npm install
```

3. Set up your configuration:
```bash
cp config.example.yaml config.yaml
```
Then edit `config.yaml` with your AO3 username and cookies (see Configuration section below)

OR run the interactive setup wizard:
```bash
npm run setup
```

## Configuration

The project uses a YAML configuration file (`config.yaml`) for all settings. Copy `config.example.yaml` to `config.yaml` and fill in your details:

```yaml
# Please enter your username in between the quotation marks. Do NOT remove the quotation marks!
username: "your_ao3_username"

# Please change to the current year as needed.
# If you want to see your wrapped from a previous/non-current year, you MUST also change 'startPage' below!
wrappedYear: 2025

# OPTIONAL, DON'T CHANGE OTHERWISE - this is only if you want your wrapped from a previous year
# If so, set this to the page in your history where works from your chosen year begin appearing
startPage: 1

# OPTIONAL - change wait time (in seconds)
waitTime: 120

batchSize: 5         # Pages to fetch simultaneously
batchDelay: 2000     # Milliseconds delay between batches

# Please enter your cookie values in between the quotation marks. Do NOT remove the quotation marks!
cookies:
  __cf_bm: "..."
  _cfuvid: "..."
  _otwarchive_session: "..."
  cf_clearance: ""   # If you don't have a cf_clearance value, just leave it blank

# OPTIONAL - fic titles to exclude (example format: ["Title 1", "Title 2"])
ficsToExclude: []

# OPTIONAL - same but for authors
authorsToExclude: []
```

### Getting Your Cookies

**This must be done on a computer** (cookies can't be accessed on mobile devices).

1. **Log into AO3** in your browser (preferably on the same computer running this script)

2. **Open Developer Tools:**
   - **Chrome/Edge**: Right-click anywhere → "Inspect" → Go to "Application" tab
   - **Firefox**: Right-click anywhere → "Inspect" → Go to "Storage" tab
   - **Safari**: Preferences → Advanced → Enable "Show Develop menu" → Develop → Show Web Inspector → "Storage" tab

3. **Find Cookies:**
   - In the left sidebar, expand "Cookies"
   - Click on "https://archiveofourown.org"

4. **Copy Cookie Values:**
   - Click on each cookie name to see its value
   - Copy the values for:
     - `__cf_bm`
     - `_cfuvid`
     - `_otwarchive_session`
     - `cf_clearance` (if present - **it's OK if you don't have this one!**)

5. **Paste into config.yaml**

**Important Notes:**
- Cookies expire after some time. If you get authentication errors, just refresh your cookies
- If you can't find `cf_clearance`, leave it as an empty string - it's not always required
- Your cookies give access to your account - never share your `config.yaml` file!

## Usage

### Step 1: Collect Data

Run the Node.js script:

```bash
npm start
```

or

```bash
node ao3-wrapped.js
```

The script will:
1. Show a progress bar while fetching your reading history
2. Process all fics from the specified year
3. Generate statistics
4. Save all data to `ao3_wrapped_output/ao3_wrapped_data.json`

### Step 2: Generate Images

1. Install Python dependencies:
   ```bash
   pip install pillow unidecode
   ```

2. Run the Python image generator:
   ```bash
   python generate_images_from_json.py
   ```

This will create 4 beautiful wrapped images in the `ao3_wrapped_output/` folder!

## Output

All files are saved to `ao3_wrapped_output/`:

**From Node.js script:**
- **`ao3_wrapped_data.json`** - Complete statistics in JSON format for further analysis

**From Python script:**
- **`ao3_wrapped_pg_1.png`** - Overview with total fics, words, and fun comment about your reading
- **`ao3_wrapped_pg_2.png`** - Favorite fandoms and character
- **`ao3_wrapped_pg_3.png`** - Favorite ships and authors
- **`ao3_wrapped_pg_4.png`** - Longest reads, favorite tags, and rating

**Assets:**
- **`assets/templates/`** - Gradient background templates (1.png through 4.png)
- **`assets/fonts/`** - Font files for image generation

## Important Notes

⚠️ **Rate Limiting & AO3 Server Health**: 
- This script includes automatic rate limiting to respect AO3's servers
- Default settings fetch 5 pages simultaneously with 2-second delays between batches
- **Please don't run the script too often** - excessive requests can overwhelm AO3's servers
- If you encounter `ERR_TOO_MANY_REDIRECTS` or `Page.goto` errors, AO3's traffic control is engaged - please wait a few hours before trying again
- Consider increasing `waitTime` from 5 to 10+ seconds if you have a large history

⚠️ **Based on Your History**: 
- Results are based on your AO3 history, which includes fics you visited but may not have fully read
- The script analyzes when you last viewed each fic in the specified year
- Make sure "Additional Tags" are enabled in your AO3 history settings to get proper tag statistics

⚠️ **Privacy & Security**: 
- Your cookies provide access to your account - keep them private!
- Never share your `config.yaml` file
- This script runs entirely on your computer - no data is sent to third parties
- Cookies expire periodically - if authentication fails, just get fresh cookies from your browser

⚠️ **Session Expiry**: 
- If you see authentication errors, your cookies have likely expired
- Simply get new cookies from your browser following the instructions above

## Troubleshooting

### "Error loading config.yaml"
- Make sure you copied `config.example.yaml` to `config.yaml`
- Verify the YAML syntax is correct (no tabs, proper indentation with spaces)
- Don't use special characters in string values without proper quoting

### "Blocked by AO3" / "ERR_TOO_MANY_REDIRECTS" / "Page.goto" errors
- **AO3's traffic control is engaged** - wait a few hours before trying again
- Check that your cookies are still valid (get fresh ones from your browser)
- Increase `waitTime` in config.yaml from 5 to 10 or even 20 seconds
- AO3's servers may be under heavy load - try during off-peak hours

### "'NoneType' object has no attribute" errors (Python script)
- Make sure `ao3_wrapped_data.json` was generated successfully by the Node.js script first
- Verify your JSON file has all required fields
- Check that you have Pillow installed: `pip install pillow unidecode`

### Python image generation errors
- Ensure Python 3 is installed and in your PATH
- Install required dependencies: `pip install pillow unidecode`
- Make sure the font file exists at `assets/fonts/LeagueSpartan-Bold.ttf`

### "No fics found"
- Verify you read fics in the specified year
- Check that your username is correct
- Ensure you're logged in when copying cookies

### "Only have 'Show Additional Tags' in favorite tags"
- Go to your AO3 history page and enable "Additional Tags" in your display settings
- Make sure you can actually see the tags on your history page before running the script

## Customization & Modifications

Want to customize your wrapped? Here are some ideas:

- **Analyze your bookmarks instead**: Modify the script to fetch from your bookmarks page
- **Do your entire history**: Set `wrappedYear` to your account creation year and remove year filtering
- **Exclude certain ships/fandoms**: Use the `ficsToExclude` or `authorsToExclude` options in config.yaml
- **Get more than top 5 tags**: Edit the script to increase limits in the statistics section
- **Analyze your own works**: Modify to fetch from your works page instead of history

## Credits

This Node.js implementation is inspired by the original [AO3 Wrapped Google Colab project](https://colab.research.google.com/drive/19CaVgSekmWGVbYcppns_hw8wTofY5D5q) created by:
- **[@kyucultures](https://x.com/kyucultures)** ([soupbanana](https://github.com/soupbanana) on GitHub) - Original Python/Colab version
- **[u/lynx-laurel](https://www.reddit.com/r/AO3/comments/1h6xlic/ao3_wrapped/)** on Reddit - 2024 updated version

All credit for the concept and original implementation goes to them! ヾ(≧▽≦*)o

## License

MIT License - Feel free to use and modify!

## Disclaimer

This is an unofficial tool and is not affiliated with Archive of Our Own or the Organization for Transformative Works. 

**Please use responsibly:**
- Respect AO3's servers and rate limits
- Don't run the script excessively
- AO3 is a volunteer-run, donation-funded archive - be kind to their infrastructure! 💚
