from fastapi import FastAPI
from persian import JalaliDatetime
from datetime import datetime

app = FastAPI()

# Endpoint to convert Gregorian date to Persian date
@app.get("/convert_to_persian")
def convert_to_persian(year: int, month: int, day: int):
    # Convert Gregorian date to Persian
    gregorian_date = datetime(year, month, day)
    persian_date = JalaliDatetime(gregorian_date).strftime("%Y-%m-%d")
    return {"persian_date": persian_date}

# Endpoint to get the current Persian date
@app.get("/current_persian_date")
def current_persian_date():
    # Get current date in Persian
    persian_date = JalaliDatetime.now().strftime("%Y-%m-%d")
    return {"current_persian_date": persian_date}
