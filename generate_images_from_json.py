# AO3 Wrapped - Generate Images from JSON
# This script reads ao3_wrapped_data.json and generates wrapped images

from PIL import Image
import numpy as np
from collections import Counter
import io
from PIL import ImageDraw, ImageFont
import json
from unidecode import unidecode

# LOAD DATA FROM JSON -------------------
with open('ao3_wrapped_output/ao3_wrapped_data.json', 'r') as f:
    data = json.load(f)

total_fics = data['totalFics']
total_words = data['totalWords']
longest_fic_data = data['longestFic']
top5Authors = data['top5Authors']
favCharacters = data['favCharacters']
top3Fandoms = data['top3Fandoms']
top5Tags = data['top5Tags']
favRating = data['favRating']
favShips = data['favShips']
longest5Fics = data['longest5Fics']
wrapped_year = data['year']

# Reconstruct longest_fic object for compatibility
class LongestFic:
    def __init__(self, title, authors, words):
        self.title = title
        self.authors = authors
        self.words = words

longest_fic = LongestFic(
    longest_fic_data['title'],
    longest_fic_data['authors'],
    longest_fic_data['words']
)

print("Data loaded successfully!")
print(f"Total fics: {total_fics}")
print(f"Total words: {total_words}")
print(f"Longest fic: {longest_fic.title} ({longest_fic.words} words)")

# HELPER FUNCTIONS -------------------

def commentRating(favR):
    if favR == 'Explicit':
        com = "No judgement."
    elif favR == 'Mature':
        com = "You're a little spicy."
    elif favR == 'Teen And Up Audiences':
        com = "Jesus is proud."
    elif favR == 'General Audiences':
        com = "We love to see it!"
    else:
        com = " "
    return com

def commentWords(wordsTot):
    if wordsTot < 50000:
        com = "Congrats, it seems that you touch grass."
    elif wordsTot < 120000:
        com = "That's a whole novel!"
    elif wordsTot < 250000:
        com = "That's almost the longest \nHarry Potter book!"
    elif wordsTot < 320000:
        com = "Look at that, that could be \na A Song of Ice and Fire book!"
    elif wordsTot < 450000:
        com = "You've almost finished \nthe Earthsea series!"
    elif wordsTot < 600000:
        com = "That's almost the equivalent \nof the Lord of the Ring series!"
    elif wordsTot < 1000000:
        com = "That's almost the equivalent \nof the Harry Potter series!"
    elif wordsTot < 1800000:
        com = "That's almost the equivalent \nof the Song of Ice & Fire series!"
    elif wordsTot > 1800000:
        com = f"Wow, that's about {wordsTot//365} words a day."
    return com

def commentLength(l):
    com = ""
    if l >= 1000 and l <= 5000:
        com = "You're more of a oneshot \nkind of person."
    elif l < 50000:
        com = "Hey, that's the \naverage length of a novella!"
    elif l < 100000:
        com = "That's around the length of \nof the first Harry Potter book!"
    elif l < 120000:
        com = "Good job, you've basically \nread a large novel!"
    elif l > 120000:
        com = "This one is longer \nthan your average novel!"
    elif l > 1000000:
        com = "Wow, that's one dedicated author."
    return com

def commentTrope(trope):
    if trope == 'Not Canon Compliant' or trope == 'Alternate Universe - Canon Divergence':
        com = "Canon? What canon?"
    elif trope == 'Fluff':
        com = "I see you're keeping your dentist busy."
    elif (trope == 'Angst' or trope == "Hurt No Comfort" or trope == "Whump" or trope == 'Death'
          or trope == 'Violence' or trope == 'Blood' or trope == 'Abuse' or trope == 'Hurt' or trope == 'Character Death'):
        com = "...Are you okay, friend?"
    elif (trope == 'Sexual Content' or trope == 'Sex' or trope == 'Smut'
          or trope == 'Oral Sex' or trope == 'Anal Sex' or trope == 'Anal'
          or trope == 'BDSM' or trope == "Porn" or trope == "Bottoming"):
        com = "Bonk??"
    elif trope == 'Hurt/Comfort':
        com = "... emphasis on Comfort."
    elif trope == 'Humor' or trope == 'Crack' or trope == 'Light-Hearted':
        com = "Better laugh than cry, right?"
    elif trope == 'Established Relationship':
        com = "Ah yes, we love the domesticity."
    elif trope == 'Happy Ending':
        com = "We all like those."
    elif trope == 'One Shot':
        com = "Make it short!"
    elif trope == 'Slow Burn' or trope == 'Pining' or trope == "Friends to Lovers":
        com = "I can smell the pine trees from here."
    elif trope == 'Happy Ending' or trope == 'Angst with a Happy Ending':
        com = "We all need the happy ending."
    elif trope == 'Plot What Plot/Porn Without Plot':
        com = "Who needs plot?"
    elif trope == 'Fluff and Angst' or trope == "Fluff and Smut":
        com = "Because why not both?"
    elif trope == 'Enemies to Lovers':
        com = "Ohh, you wanna kiss me so bad."
    elif trope == 'Alternate Universe - College/University' or trope == "University" or trope == "Canon Compliant":
        com = "An entire world of fiction, and this is where you go."
    elif trope == 'Alpha/Beta/Omega Dynamics':
        com = "Hey, it's knot anything to be ashamed of."
    elif trope == 'Dead Dove: Do Not Eat':
        com = 'Close that fridge!'
    elif trope == 'Incest':
        com = "Sweet Home Alabama"
    else:
        com = "Never gets old."
    return com

def splitString(a, maxl):
    ret = [a]
    for i in range((len(a)-1)//maxl):
        curr_str = ret[-1]
        first_space = maxl
        while first_space > 0 and curr_str[first_space] != ' ':
            first_space = first_space-1
        
        if first_space == 0:
            ret[-1] = curr_str[:maxl-2] + '..\n'
            ret.append(curr_str[maxl-2:])
        else:
            ret[-1] = curr_str[:first_space] + '\n'
            ret.append(curr_str[first_space+1:])
    
    return "".join(ret)

def toEnglish(a):
    return unidecode(a)

def splitFandom(a):
    return a.replace(' | ', ' |\n', 1)

def splitShip(ship):
    if "/" in ship:
        i = ship.index('/')
        return toEnglish(ship[:i+1]) + '\n' + toEnglish(ship[i+1:])
    if "&" in ship:
        i = ship.index('&')
        return toEnglish(ship[:i+1]) + '\n' + toEnglish(ship[i+1:])
    
    return splitString(ship, 20)

def splitAU(AU):
    i = AU.index('-')
    return AU[:i+1] + '\n' + AU[i+1:]

# Calculate comments
com_wordsTot = commentWords(total_words)
com_rating = commentRating(favRating[0][0])
com_longest = commentLength(longest_fic.words)
com_trope = commentTrope(top5Tags[0][0])

# Load fonts
fontBig = ImageFont.truetype("./assets/fonts/LeagueSpartan-Bold.ttf", 150)
fontMed = ImageFont.truetype("./assets/fonts/LeagueSpartan-Bold.ttf", 70)
fontSmall = ImageFont.truetype("./assets/fonts/LeagueSpartan-Bold.ttf", 50)
fontSmaller = ImageFont.truetype("./assets/fonts/LeagueSpartan-Bold.ttf", 35)

fontMed_maxLetters = 19

# IMAGE GENERATION -------------------

### FIRST PIC -------------------------------------
print("Generating image 1...")
image1 = Image.open('assets/templates/1.png')
imgW, imgH = image1.size
d1 = ImageDraw.Draw(image1)
red = (151, 0, 0)

## ---------
text1 = str(total_fics)
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text1, font=fontBig)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 550), text1, font=fontBig, fill=red)

## ---------
text2 = str(total_words)
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text2, font=fontBig)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 900), text2, font=fontBig, fill=red)
text3 = "words"
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text3, font=fontMed)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 1030), text3, font=fontMed, fill=(0, 0, 0))
text3 = com_wordsTot
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
w, h = right - left, top - bottom
d1.text((imgW/2, 1150), text3, font=fontSmall, fill=(0, 0, 0), anchor='mm', align='center')

## ---------
text4 = longest_fic.title
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text4, font=fontMed)
w, h = right - left, top - bottom
if w > 650:
    # split
    text4 = splitString(text4, fontMed_maxLetters)
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text4, font=fontMed)
w, h = right - left, top - bottom
d1.text((imgW/2, 1430 - h/2), text4, font=fontMed, fill=red, align='center', anchor='mm')

text5 = "by "
for author in longest_fic.authors[:-1]:
    text5 += author + ', '
text5 += longest_fic.authors[-1]

left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text5, font=fontMed)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 1600), text5, font=fontMed, fill=(0, 0, 0))

text6 = com_longest
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text6, font=fontSmall)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 1680), text6, font=fontSmall, fill=(0, 0, 0), align='center')

text7 = str(wrapped_year)
left, top, right, bottom = d1.textbbox([imgW/2, imgH/2], text7, font=fontMed)
w, h = right - left, top - bottom
d1.text((imgW/2 - w/2, 280), text7, font=fontMed, fill=(0, 0, 0))

### SAVE IMAGE 1
image1.save("ao3_wrapped_output/ao3_wrapped_pg_1.png", format='PNG')
print("Image 1 saved!")

### SECOND PIC -------------------------------------
print("Generating image 2...")
image2 = Image.open('assets/templates/2.png')
imgW, imgH = image2.size
d2 = ImageDraw.Draw(image2)

## ---------
text1 = toEnglish(top3Fandoms[0][0])
left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text1, font=fontMed)
w, h = right - left, top - bottom
while w > 850 and ' | ' in text1:
    text1 = splitFandom(text1)
    left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text1, font=fontMed)
    w, h = right - left, top - bottom
d2.text((imgW/2, 700-h/2), text1, font=fontMed, fill=(250, 250, 250), align='center', anchor='mm')

if len(top3Fandoms) > 1:
    text2 = toEnglish(top3Fandoms[1][0])
    left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text2, font=fontSmall)
    w, h = right - left, top - bottom
    while w > 850 and ' | ' in text2:
        text2 = splitFandom(text2)
        left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text2, font=fontSmall)
        w, h = right - left, top - bottom
    d2.text((imgW/2 - w/2, 930), text2, font=fontSmall, fill=red, align='center')
    h2 = h

if len(top3Fandoms) > 2:
    text3 = '&'
    left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
    w, h = right - left, top - bottom
    d2.text((imgW/2- w/2, 1020 + h2/2+ 30), text3, font=fontSmall, fill=(0, 0, 0))

    text3 = toEnglish(top3Fandoms[2][0])
    left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
    w, h = right - left, top - bottom
    while w > 850 and ' | ' in text3:
        text3 = splitFandom(text3)
        left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
        w, h = right - left, top - bottom
    d2.text((imgW/2 - w/2, 1050 + h2/2 + 50), text3, font=fontSmall, fill=red, align='center')

## ---------
text4 = toEnglish(favCharacters[0][0])
left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text4, font=fontMed)
w, h = right - left, top - bottom
if w > 620:
    text4 = splitString(text4, 19)
left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text4, font=fontMed)
w, h = right - left, top - bottom
d2.text((imgW/2, 1350-h/2), text4, font=fontMed, fill=red, align='center', anchor='mm')

text5 = "who appears in " + str(favCharacters[0][1]) + " works"
left, top, right, bottom = d2.textbbox([imgW/2, imgH/2], text5, font=fontSmall)
w, h = right - left, top - bottom
d2.text((imgW/2 - w/2, 1500), text5, font=fontSmall, fill=(0, 0, 0), align='center')

### SAVE RESULT FOR IMG 2
image2.save("ao3_wrapped_output/ao3_wrapped_pg_2.png", format='PNG')
print("Image 2 saved!")

### THIRD PIC -------------------------------------
print("Generating image 3...")
image3 = Image.open('assets/templates/3.png')
imgW, imgH = image3.size
d3 = ImageDraw.Draw(image3)

## ---------
text1 = splitShip(favShips[0][0])
left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text1, font=fontMed)
w, h = right - left, top - bottom
d3.text((40, 320-h/2), text1, font=fontMed, fill=(0, 0, 0))

if len(favShips) > 1:
    text2 = splitShip(favShips[1][0])
    left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text2, font=fontSmall)
    w, h = right - left, top - bottom
    d3.text((380, 570-h/2), text2, font=fontSmall, fill=(0, 0, 0))

if len(favShips) > 2:
    text3 = splitShip(favShips[2][0])
    left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text3, font=fontSmaller)
    w, h = right - left, top - bottom
    d3.text((690, 780-h/2), text3, font=fontSmaller, fill=(0, 0, 0))

## ---------
text1 = str(favShips[0][1]) + " fics"
left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text1, font=fontSmall)
w, h = right - left, top - bottom
d3.text((100, 550-h/2), text1, font=fontSmall, fill=(250, 250, 250))

if len(favShips) > 1:
    text2 = str(favShips[1][1]) + " fics"
    left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text2, font=fontSmall)
    w, h = right - left, top - bottom
    d3.text((450, 760-h/2), text2, font=fontSmall, fill=(250, 250, 250))

if len(favShips) > 2:
    text3 = str(favShips[2][1]) + " fics"
    left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
    w, h = right - left, top - bottom
    d3.text((800, 930-h/2), text3, font=fontSmall, fill=(250, 250, 250))

## ---------
for i in range(len(top5Authors)):
    text = top5Authors[i][0]
    left, top, right, bottom = d3.textbbox([imgW/2, imgH/2], text, font=fontMed)
    w, h = right - left, top - bottom
    d3.text((imgW/2 - w/2, 1400 + i*70), text, font=fontMed, fill=(0, 0, 0))

### SAVE RESULT FOR IMG 3
image3.save("ao3_wrapped_output/ao3_wrapped_pg_3.png", format='PNG')
print("Image 3 saved!")

### FOURTH PIC -------------------------------------
print("Generating image 4...")
image4 = Image.open('assets/templates/4.png')
imgW, imgH = image4.size
d4 = ImageDraw.Draw(image4)

## ---------
text1 = top5Tags[0][0]
if '-' in text1:
    text1 = splitAU(text1)
elif '/' in text1:
    text1 = splitShip(text1)
elif len(text1) > 20:
    text1 = splitString(text1, 20)

left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text1, font=fontMed)
w, h = right - left, top - bottom
d4.text((650, 400-h/2), text1, font=fontMed, fill=red, anchor="mm")

text = "with " + str(top5Tags[0][1]) + " works"
left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text, font=fontSmall)
w, h = right - left, top - bottom
d4.text((500, 500-h/2), text, font=fontSmall, fill=(0, 0, 0))

text2 = splitString(com_trope, 20)
left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text2, font=fontSmaller)
w, h = right - left, top - bottom
d4.text((670- w/2, 580-h/2), text2, font=fontSmaller, fill=(0, 0, 0))

## ---------

if len(top5Tags) > 1:
    text3 = top5Tags[1][0]
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
    w, h = right - left, top - bottom
    if '-' in text3:
        text3 = splitAU(text3)
    elif '/' in text3:
        text3 = splitShip(text3)
    elif len(text3) > 20:
        text3 = splitString(text3, 20)

    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text3, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((770, 880-h/2), text3, font=fontSmall, fill=red, anchor="mm")

if len(top5Tags) > 2:
    text4 = top5Tags[2][0]
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text4, font=fontSmall)
    w, h = right - left, top - bottom
    if '-' in text4:
        text4 = splitAU(text4)
    elif '/' in text4:
        text4 = splitShip(text4)
    elif len(text4) > 20:
        text4 = splitString(text4, 20)

    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text4, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((700, 1170-h/2), text4, font=fontSmall, fill=red, anchor="mm")

if len(top5Tags) > 3:
    text5 = top5Tags[3][0]
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text5, font=fontSmall)
    w, h = right - left, top - bottom
    if '-' in text5:
        text5 = splitAU(text5)
    elif '/' in text5:
        text5 = splitShip(text5)
    elif len(text5) > 20:
        text5 = splitString(text5, 20)

    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text5, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((600, 1420-h/2), text5, font=fontSmall, fill=red, anchor="mm")

## ---------

if len(top5Tags) > 1:
    text = "with " + str(top5Tags[1][1]) + " works"
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((580, 960-h/2), text, font=fontSmall, fill=(0, 0, 0))

if len(top5Tags) > 2:
    text = "with " + str(top5Tags[2][1]) + " works"
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((500, 1250-h/2), text, font=fontSmall, fill=(0, 0, 0))

if len(top5Tags) > 3:
    text = "with " + str(top5Tags[3][1]) + " works"
    left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text, font=fontSmall)
    w, h = right - left, top - bottom
    d4.text((420, 1490-h/2), text, font=fontSmall, fill=(0, 0, 0))

## ---------
text6 = favRating[0][0]
if text6 == 'Teen And Up Audiences':
    text6 = text6[:12] + "\n" + text6[12:]

left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text6, font=fontMed)
w, h = right - left, top - bottom
d4.text((300- w/2, 1700-h/2), text6, font=fontMed, fill=(250, 250, 250))

text7 = "that's " + str(favRating[0][1]) + " works."
left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text7, font=fontSmall)
w, h = right - left, top - bottom
d4.text((570, 1750-h/2), text7, font=fontSmall, fill=(0, 0, 0))

text8 = com_rating
left, top, right, bottom = d4.textbbox([imgW/2, imgH/2], text8, font=fontSmall)
w, h = right - left, top - bottom
d4.text((570, 1800-h/2), text8, font=fontSmall, fill=(0, 0, 0))

### SAVE RESULT FOR IMG 4------------------------------------
image4.save("ao3_wrapped_output/ao3_wrapped_pg_4.png", format='PNG')
print("Image 4 saved!")

print("\nAll images generated successfully!")
print("Files created:")
print("  - ao3_wrapped_output/ao3_wrapped_pg_1.png")
print("  - ao3_wrapped_output/ao3_wrapped_pg_2.png")
print("  - ao3_wrapped_output/ao3_wrapped_pg_3.png")
print("  - ao3_wrapped_output/ao3_wrapped_pg_4.png")
