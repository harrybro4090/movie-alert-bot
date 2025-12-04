import telebot
import requests
import schedule
import time
import random
import pytz
from datetime import datetime

# Environment variables (set in Railway later)
BOT_TOKEN = '8475489382:AAGZ-8RaEt9A1FTMCtiICx8-YovIktJDcPI'  # Replace with your token
CHANNEL_ID = '-1003304050641'  # e.g., -1001234567890
TMDB_API_KEY = '19a6aa0fa62d3e7b3aaf79c12d60d779'  # From TMDb

bot = telebot.TeleBot(BOT_TOKEN)

# Function to fetch a random "now playing" movie from TMDb
def get_random_movie():
    url = f"https://api.themoviedb.org/3/movie/now_playing?api_key={TMDB_API_KEY}&language=en-US&page={random.randint(1, 5)}"
    response = requests.get(url)
    if response.status_code == 200:
        movies = response.json()['results']
        movie = random.choice(movies)
        poster_url = f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None
        trailer_search = f"https://www.youtube.com/results?search_query={movie['title']}+official+trailer"
        return {
            'title': movie['title'],
            'overview': movie['overview'][:150] + '...' if movie['overview'] else 'No synopsis available.',
            'rating': movie['vote_average'],
            'release_date': movie['release_date'],
            'poster': poster_url,
            'trailer': trailer_search
        }
    return None

# Function to post morning update (8:30 AM)
def post_morning():
    movie = get_random_movie()
    if not movie:
        bot.send_message(CHANNEL_ID, "🌅 GOOD MORNING MOVIE LOVERS!\n\n🔥 *Fresh Release Alert*\n\nToday's pick: Check TMDb for updates!\n\n#MorningMovieDose")
        return
    
    text = f"""🌅 GOOD MORNING MOVIE LOVERS!  

🔥 *Fresh Release Alert*  
{movie['title']} ({movie['release_date']})  
Rating: {movie['rating']}/10  

{movie['overview']}  

🎬 Trailer: {movie['trailer']}  

What's your morning watch? ☕  

#MorningMovieDose #{movie['title'].replace(' ', '')}"""
    
    if movie['poster']:
        bot.send_photo(CHANNEL_ID, movie['poster'], caption=text)
    else:
        bot.send_message(CHANNEL_ID, text, parse_mode='Markdown')

# Function to post afternoon recommendation (3:00 PM) - e.g., a "popular" movie
def post_afternoon():
    url = f"https://api.themoviedb.org/3/movie/popular?api_key={TMDB_API_KEY}&language=en-US&page=1"
    response = requests.get(url)
    if response.status_code == 200:
        movie = response.json()['results'][0]  # Top popular
        text = f"""⏰ AFTERNOON RECOMMENDATION  

🎬 *Hidden Gem You Missed*  
{movie['title']}  
IMDb: {movie['vote_average']}/10  

A must-watch for fans of epic stories.  

Watch now: Search on Netflix/Prime!  

Save if you'll add to your list 😎  

#MovieRecommendation #{movie['title'].replace(' ', '')}"""
        bot.send_message(CHANNEL_ID, text, parse_mode='Markdown')

# Function to post evening alert (9:00 PM) - e.g., trending
def post_evening():
    movie = get_random_movie()  # Reuse for simplicity
    if not movie:
        bot.send_message(CHANNEL_ID, "🌙 TONIGHT’S PERFECT WATCH\n\n*Movie of the Night*\n\nPick something epic tonight!\n\n#MovieNight")
        return
    
    text = f"""🌙 TONIGHT’S PERFECT WATCH  

*Movie of the Night*  
{movie['title']}  
Now in theaters!  

{movie['overview']}  

Who’s watching tonight? Drop a 🎥 below!  

#MovieNight #{movie['title'].replace(' ', '')}"""
    
    if movie['poster']:
        bot.send_photo(CHANNEL_ID, movie['poster'], caption=text)
    else:
        bot.send_message(CHANNEL_ID, text, parse_mode='Markdown')

# Schedule the jobs (in your timezone)
tz = pytz.timezone('Asia/Karachi')  # Change to yours, e.g., 'America/New_York'
schedule.every().day.at("08:30").do(post_morning).tag('morning')
schedule.every().day.at("15:00").do(post_afternoon).tag('afternoon')
schedule.every().day.at("21:00").do(post_evening).tag('evening')

# Main loop to run forever
def run_bot():
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == '__main__':
    print("Bot starting... Posts scheduled for 8:30AM, 3PM, 9PM.")
    run_bot()
