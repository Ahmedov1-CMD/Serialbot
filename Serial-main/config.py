from dotenv import dotenv_values

env = dotenv_values('.env')

TOKEN = env['TOKEN']
ADMIN = env['ADMIN']
BOT_USER = env['BOT_USER']
BOT_ID = env['BOT_ID']