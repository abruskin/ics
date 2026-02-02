# This is a sample Python script.

# Press ⌃R to execute it or replace it with your code.
# Press Double ⇧ to search everywhere for classes, files, tool windows, actions, and settings.


from googleapiclient.discovery import build
import re
import os
from datetime import datetime, timedelta
from calendar_link import CalendarEvent, CalendarGenerator
from zoneinfo import ZoneInfo

link_list = []
prep = []

API_KEY = os.getenv("GOOGLE_YOUTUBE_DATA_API_KEY")
YOUTUBE_URL = "https://www.youtube.com/watch?v=NbvPuFMxkNE"

def get_list():
    try:
        with open('list.txt', 'r', encoding='utf-8') as f:
            for x in f:
                link_list.append(x.strip())
    except FileNotFoundError:
        print("The file was not found.")
    except IOError:
        print("An I/O error occurred while performing file operations.")


def get_video_info(video_url, api_key):
    # Extract the video ID from the URL
    # The video ID is located after 'v=' in the URL
    video_id_match = re.search(r"(?<=v=)[\w-]+", video_url)
    if not video_id_match:
        print("Error: Could not find a valid video ID in the URL.")
        return None
    video_id = video_id_match.group(0)

    # Build the YouTube service object
    youtube = build('youtube', 'v3', developerKey=api_key)

    # Make the API request to the videos().list method
    request = youtube.videos().list(
        part="snippet,contentDetails,statistics", # Request snippet, content details, and statistics
        id=video_id
    )

    try:
        response = request.execute()

        # Check if the video was found
        if not response['items']:
            print(f"Error: No video found with ID {video_id}")
            return None

        # Extract desired information
        video_data = response['items'][0]
        snippet = video_data['snippet']
        content_details = video_data['contentDetails']
        statistics = video_data['statistics']

        info = {
            'Title': snippet['title'],
            'Duration': content_details['duration'], # Duration is in ISO 8601 format (e.g., PT1H30M15S)
        }

        return info

    except Exception as e:
        print(f"An API error occurred: {e}")
        return None

def get_all_video_info(link_list, api_key):
    for item in link_list:
        # print(item)
        info=get_video_info(item, api_key)
        title = info["Title"]
        duration = info["Duration"]
        print(item, title, duration)
        dict = {
            "link": item,
            "title": title,
            "duration": duration
        }
        prep.append(dict)

def add_start_date(list_of_dictionaries):
    starting_start_date = datetime( 2026,  2, 2, 7, 00, tzinfo=ZoneInfo("America/Chicago"))
    for i in range(30):
        start = starting_start_date + timedelta(days=i)
        list_of_dictionaries[i]["start"] = start

def make_ics_file(dict):

    # parse duration
    minutes = int(re.search("(?<=PT)\d+(?=M)", dict["duration"]).group())
    seconds = int(re.search("(?<=M)\d+(?=S)", dict["duration"]).group())

    # Create an event
    event = CalendarEvent(
        title=dict["title"],
        start_time= dict["start"],
        end_time= dict["start"] + timedelta(minutes=minutes, seconds=seconds),
        description=dict["link"]
    )

    # Generate calendar links
    generator = CalendarGenerator()

    # Generate ICS file content
    ics_content = generator.generate_ics(event)

    #parse file name
    filename = dict["title"].replace(" ", "_")
    with open(f"{filename}.ics", "w") as f:
        f.write(ics_content)


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    get_list()
    get_all_video_info(link_list, API_KEY)
    add_start_date(prep)
    for item in prep:
        make_ics_file(item)



# See PyCharm help at https://www.jetbrains.com/help/pycharm/
