from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from selenium.common.exceptions import StaleElementReferenceException

import os
import sys
import time

from easygui import *

from Merge_Sort_readable import merge_sort_nums_clean as merge_sort

import pandas as pd
import openpyxl
import numpy as np


service = Service(executable_path='venv/Scripts/geckodriver.exe') # Create service object
driver = webdriver.Firefox(service=service) # Create a webdriver object that uses the service object above

archive = r'https://doclures.com/podcast-archive/' # The home page where all archived podcasts are stored

pgCounter = 1 # Podcast page index
xpathLocatorStr = f"(//h2[@class='entry-title']/a)"
data = {'WebElm1':[]}
dfModified = True
df = pd.DataFrame(data)
indivContentFilePath = f'INDIVIDUAL_PODCASTS_CONTENT.xlsx'
allContentFilePath = f'ALL_PODCAST_CONTENT.xlsx'
errorLog = f'ErrorMessageLog.txt'

# Define new class to wrap located web elements to relocate after returning to podcast page
class wrappedWebElement:
    def __init__(self,webElem,locator):
        self.webElem = webElem
        self.locator = locator

    def __getattr__(self,attr):
        return getattr(self.webElem,attr)

    def refresh_and_click(self):
        refreshedElem = WebDriverWait(driver,20).until(EC.element_to_be_clickable((By.XPATH, self.locator)))
        refreshedElem.click()

# Define error messages
class ErrorMessage:
    def __init__(self,errorType):
        self.errorType = errorType

    def genErrMsg(self,**kwargs): # Some messages require different inputs.
        msgTxt = ''

        with open(errorLog, 'at') as log:

            if self.errorType == 'Empty Scrape':
                msgTxt += f'No content captured for Podcast #{pdCounter}, Page #{pgCounter}\n'

            else:
                raise Exception('Requested error type not defined.')

            log.write(msgTxt)

def end_script():
    print('Script has been closed.')
    driver.quit()
    sys.exit(0)

# Clear existing files
filesList = [allContentFilePath,indivContentFilePath,errorLog]

if ccbox('Do you want to clear remaining existing files?','Please Confirm') == True:
    for i in filesList:
        if os.path.exists(i):
            os.remove(i)

# Option to scrape everything or specific podcasts
modes = ['All Podcasts', 'Specific Podcasts','Exit']
modeButtonBox = ''

modeButtonBox = buttonbox(f'What would you like to scrape?','Scraping Mode',choices=modes)

if modeButtonBox == modes[2]:
    end_script()

# Scrape entire archive
if modeButtonBox == modes[0]:

    # Functionality to continue from a previous failed point
    startAt = integerbox(f'Please enter the starting Podcast number',f'Scrape All',1,1,650)

    driver.get(archive)  # Open the page

    localPageIndex = 0
    pdCounter = 1

    while pdCounter <= startAt:

        PC_titles = driver.find_elements(By.XPATH, xpathLocatorStr)  # Collate all podcast title elements on page
        wrappedTitles = [wrappedWebElement(title, f'{xpathLocatorStr}[{i + 1}]') for i, title in enumerate(PC_titles)]  # Wrap web element objects

        for i, PC in enumerate(wrappedTitles):

            print(PC.text)
            if pdCounter >= startAt:
                break

            # Add a new blank dataframe row so that the podcast content still aligns with the correct rows in excel
            new_row = {}
            new_row_df = pd.DataFrame(data=new_row,index=[pdCounter])
            df = pd.concat([df,new_row_df])

            pdCounter += 1
            localPageIndex += 1



        if pdCounter >= startAt:
            break

        time.sleep(2)
        nextPageButton = WebDriverWait(driver,10).until(EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, 'Older Entries')))
        time.sleep(2)
        nextPageButton.click()
        pgCounter += 1
        localPageIndex = 0

    while len(driver.find_elements(By.PARTIAL_LINK_TEXT,'Older Entries'))==1: # Continue to iterate through topics if there is 1 instance of 'Older Entries' button on the page

        time.sleep(5)
        PC_titles = driver.find_elements(By.XPATH, xpathLocatorStr) # Collate all podcast title elements on page
        wrappedTitles = [wrappedWebElement(title,f'{xpathLocatorStr}[{i+1}]') for i, title in enumerate(PC_titles)] # Wrap web element objects
        page_url = driver.current_url
        print(f'Now scraping Page #{pgCounter}')

        # Iterate through all podcast pages and scrape content
        for i,PC in enumerate(wrappedTitles[localPageIndex:]):
            PC.refresh_and_click()
            time.sleep(3)
            smry_elem = WebDriverWait(driver,10).until(EC.presence_of_all_elements_located((By.XPATH,"//div[@class='et_pb_text_inner']")))
            PC_url = driver.current_url

            # Check for empty scrape
            if len(smry_elem)==0:
                emptyScrapeMsg = ErrorMessage('Empty Scrape')
                emptyScrapeMsg.genErrMsg(pdCounter=pdCounter, pgCounter=pgCounter)
            time.sleep(2)

            # Extend dataframe if number of elements is longer than the current dataframe
            if len(smry_elem) > len(df.columns):
                currentDfCols =  len(df.columns)
                diff = len(smry_elem) - currentDfCols
                newColNums = list(range(diff))

                for i in newColNums:
                    col_name = f'WebElm{currentDfCols+1+i}'
                    df[col_name] = pd.Series(dtype='str')

                dfModified = True # Keep track of if the df columns have been modified


            # Parse scraped text into a new dataframe row
            new_row = {}
            for i,elem in enumerate(smry_elem):
                if elem.text[:9] == "Subscribe":
                    pass
                else:
                    new_row[f'WebElm{i+1}'] = elem.text
            new_row_df = pd.DataFrame(data=new_row,index=[pdCounter])
            df = pd.concat([df,new_row_df])

            # Write scraped text to excel file
            if dfModified == True:
                with pd.ExcelWriter(allContentFilePath, mode='w', engine='openpyxl') as writer:
                    df.to_excel(writer) # Rewrite the whole df into the excel file if it's been modified

                dfModified = False

            else:
                with pd.ExcelWriter(allContentFilePath, mode='a', engine='openpyxl',if_sheet_exists='overlay') as writer:

                    new_row_df.to_excel(writer,index=[pdCounter],header=False,startrow=pdCounter)

            print(f'Finished writing Podcast #{pdCounter}, Page #{pgCounter})')
            driver.get(page_url)
            time.sleep(5)
            while driver.current_url == PC_url:
                driver.get(page_url)
                time.sleep(5)
            pdCounter += 1

        nextPageButton = driver.find_element(By.PARTIAL_LINK_TEXT,'Older Entries')
        nextPageButton.click()
        time.sleep(2)
        pgCounter += 1
        localPageIndex = 0

    print(f'*********ALL PAGES COMPLETE*********')

# Scrape specific podcasts
elif modeButtonBox == modes[1]:

    proceedOptions = ['Begin', 'Go Back', 'Cancel']
    choice2Proceed = proceedOptions[1]
    while choice2Proceed == proceedOptions[1]:

        inputStr = enterbox(f"Please enter the podcast numbers you'd like to scrape.\n" \
                            f'Separate each number with a comma.\n' \
                            f'The podcast numbers should be counted from the START of the Podcast Archive Homepage.', \
                            'Enter Podcast Numbers for Scraping')

        if inputStr == None:
            end_script()

        podcastList = []
        invalidItemsList = []

        # Keep requesting entries if there are no valid inputs or there are invalid inputs
        while len(podcastList) == 0 or len(invalidItemsList) > 0:

            strItems = inputStr.split(sep=',')

            # Check if entries are integers.
            for i,str in enumerate(strItems):
                if str.isdigit() == True:
                    podcastList.append(int(str))
                else:
                    invalidItemsList.append(str)

            if len(invalidItemsList) > 0:
                inputStr = enterbox(f'These entries were not valid podcast numbers.\n{invalidItemsList}\n\n' \
                                    f'Please enter the podcast numbers as whole numbers per the instructions below.\n' \
                                    f'Separate each number with a comma.\n' \
                                    f'The podcast numbers should be counted from the START of the Podcast Archive Homepage.', \
                                    'Enter Podcast Numbers for Scraping')

                if inputStr == None:
                    end_script()

                invalidItemsList = []

            if len(podcastList) == 0:
                inputStr = enterbox(f"You didn't provide any inputs.\n" \
                                    f'Please enter the podcast numbers as whole numbers per the instructions below.\n' \
                                    f'Separate each number with a comma.\n' \
                                    f'The podcast numbers should be counted from the START of the Podcast Archive Homepage.', \
                                    'Enter Podcast Numbers for Scraping')

                if inputStr == None:
                    end_script()

        # Check if user is happy with valid inputs.
        choice2Proceed = buttonbox(f'Proceed with scraping these podcasts?\n{podcastList}\n\n', \
                                   'Proceed?', \
                                   choices = proceedOptions)

    # Proceed with scraping the specified podcasts
    if choice2Proceed == proceedOptions[0]:

        # Merge sort of podcast list
        podcastList = merge_sort(podcastList)
        listIndex = 0 # Track podcasts in podcastList
        pdCounter = 1  # Podcast index

        driver.get(archive)  # Open the page

        while pdCounter <= podcastList[-1]:

            PC_titles = driver.find_elements(By.XPATH,xpathLocatorStr)  # Collate all podcast title elements on page
            wrappedTitles = [wrappedWebElement(title, f'{xpathLocatorStr}[{i + 1}]') for i, title in enumerate(PC_titles)]  # Wrap web element objects
            page_url = driver.current_url

            for i,PC in enumerate(wrappedTitles):
                if pdCounter == podcastList[listIndex]:
                    PC.refresh_and_click()
                    time.sleep(3)
                    smry_elem = WebDriverWait(driver,10).until(EC.presence_of_all_elements_located((By.XPATH,"//div[@class='et_pb_text_inner']")))

                    # Check for empty scrape
                    if len(smry_elem) == 0:
                        emptyScrapeMsg = ErrorMessage('Empty Scrape')
                        emptyScrapeMsg.genErrMsg(pdCounter=pdCounter, pgCounter=pgCounter)
                    time.sleep(2)

                    # Extend dataframe if number of elements is longer than the current dataframe
                    if len(smry_elem) > len(df.columns):
                        currentDfCols = len(df.columns)
                        diff = len(smry_elem) - currentDfCols
                        newColNums = list(range(diff))

                        for i in newColNums:
                            col_name = f'WebElm{currentDfCols + 1 + i}'
                            df[col_name] = pd.Series(dtype='str')

                        dfModified = True  # Keep track of if the df columns have been modified

                    # Parse scraped text into a new dataframe row
                    new_row = {}
                    for i, elem in enumerate(smry_elem):
                        if elem.text[:9] == "Subscribe": # Exclude common Subscribe web element being captured
                            pass
                        else:
                            new_row[f'WebElm{i + 1}'] = elem.text
                    new_row_df = pd.DataFrame(data=new_row, index=[pdCounter])
                    df = pd.concat([df, new_row_df])

                    # Write scraped text to excel file
                    if dfModified == True:

                        with pd.ExcelWriter(indivContentFilePath, mode='w', engine='openpyxl') as writer:
                            df.to_excel(writer)  # Rewrite the whole df into the excel file if it's been modified

                        dfModified = False

                    else:
                        with pd.ExcelWriter(indivContentFilePath, mode='a', engine='openpyxl',if_sheet_exists='overlay') as writer:

                            new_row_df.to_excel(writer, index=[pdCounter], header=False, startrow=listIndex+1)

                    print(f'Finished writing Podcast #{pdCounter}, Page #{pgCounter})')
                    time.sleep(5)
                    while driver.current_url == PC_url:
                        driver.get(page_url)
                        time.sleep(5)
                    listIndex += 1

                pdCounter += 1

                if pdCounter > podcastList[-1]:
                    break

            if pdCounter > podcastList[-1]:
                break

            nextPageButton = driver.find_element(By.PARTIAL_LINK_TEXT, 'Older Entries')
            time.sleep(2)
            nextPageButton.click()
            pgCounter += 1

        print(f'*********ALL REQUESTED SCRAPES COMPLETE*********')

    # Exit the script
    else:
        end_script()

# End script if while loop is exited
end_script()