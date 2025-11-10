from bs4 import BeautifulSoup # to parse HTML content
from urllib.request import urlopen # to fetch the webpage
import re # to use regular expressions
import pandas as pd # to handle data in tabular form
import numpy as np # for numerical operations
import matplotlib.pyplot as plt # for plotting

URL = "https://www.hubertiming.com/results/2018MLK"

# Fetch the webpage and parse with an explicit parser
resp = urlopen(URL) # open the URL
html = resp.read() # read the HTML content
soup = BeautifulSoup(html, 'html.parser') # parse HTML content

title = soup.title # get the title element
print(title) # print title element
print("Title of the web page:", title.text if title else 'NO TITLE') # print title text

print()

# Print all link hrefs (optional)
links = soup.find_all('a', href=True)
for link in links[:20]:  # limit output to first 20 links to avoid huge dump
    print(link.get('href'))

print('\nParsing table rows...')

# Collect table rows (td cells)
data = [] # to hold all row data
allrows = soup.find_all('tr') # find all table rows
for row in allrows:  # iterate over each row
    cells = [td.get_text(strip=True) for td in row.find_all('td')] # get text from each td
    if cells:
        data.append(cells)

if not data:
    print('No table rows with <td> found on the page. The page structure may be different.')
else:
    print(f'Found {len(data)} data rows. Showing last 2 rows:')
    print(data[-2:])

df = pd.DataFrame(data) # create DataFrame from data

# Read headers from th elements
header_list = [th.get_text(strip=True) for th in soup.find_all('th')] # get text from each th
print('Detected headers:', header_list) # print detected headers

if header_list and len(header_list) == df.shape[1]: # if header count matches columns
    df.columns = header_list # assign headers to DataFrame
else:
    if header_list: # if headers were found
        print(f"Header count ({len(header_list)}) doesn't match detected columns ({df.shape[1]}). Skipping header assignment.")

print('\nDataFrame preview:')
print(df.head()) # show first few rows

# Optional: save to Excel if desired
try:
    df.to_excel('web_results.xlsx', index=False) # save DataFrame to Excel file
    print('\nSaved results to web_results.xlsx') # confirm save
except Exception as e: # handle exceptions during file write
    print('\nCould not write Excel file:', e) # print error message


print("\nDataFrame info:")

print(df.info()) # print DataFrame info

print("\nDataFrame shape:")

print(df.shape) # print DataFrame shape (rows, columns)

# show male and female counts in a bar chart
# Determine which column holds gender information
gender_col = None 
for candidate in ['Gender', 'M/F', 'Sex']: 
    if candidate in df.columns:
        gender_col = candidate
        break

if gender_col is None:
    print('\nNo gender column found (looked for Gender, M/F, Sex). Skipping plot.')
else:
    # Filter out summary/header rows where 'Place' is not numeric
    if 'Place' in df.columns:
        data_mask = df['Place'].astype(str).str.match(r'^\d+$')
        gender_series = df.loc[data_mask, gender_col].dropna().astype(str)
    else:
        gender_series = df[gender_col].dropna().astype(str)

    counts = gender_series.value_counts()
    male_counts = counts.get('M', counts.get('Male', 0))
    female_counts = counts.get('F', counts.get('Female', 0))

    labels = ['Male', 'Female']
    counts_plot = [male_counts, female_counts]
    print(f"\nPlotting counts: Male={male_counts}, Female={female_counts}")
    plt.bar(labels, counts_plot, color=['blue', 'pink'])
    plt.title('Number of Male and Female Participants')
    plt.xlabel('Gender')
    plt.ylabel('Count')
    plt.show()