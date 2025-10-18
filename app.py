from flask import Flask, render_template, request
import requests
import os

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error = None
    if request.method == 'POST':
        try:
            city = request.form['city']
            api_key = os.environ.get('OPENWEATHERMAP_API_KEY')
            
            if not api_key:
                error = "API key is not configured. Please set the OPENWEATHERMAP_API_KEY environment variable."
                return render_template('index.html', error=error)

            api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={api_key}"
            
            response = requests.get(api_url)
            response.raise_for_status()
            
            json_data = response.json()

            weather_data = {
                "city": json_data["name"],
                "country": json_data["sys"]["country"],
                "temperature": round(json_data["main"]["temp"]),
                "feels_like": round(json_data["main"]["feels_like"]),
                "humidity": json_data["main"]["humidity"],
                "description": json_data["weather"][0]["description"],
                "icon": json_data["weather"][0]["icon"],
                "wind_speed": json_data["wind"]["speed"],
            }

        except requests.exceptions.HTTPError as http_err:
            if response.status_code == 404:
                error = f"City '{city}' not found. Please check the spelling."
            else:
                error = f"An HTTP error occurred: {http_err}"
        except requests.exceptions.RequestException as req_err:
            error = f"A network error occurred: {req_err}"
        except KeyError:
            error = "Could not parse weather data. The API response may have changed."
        except Exception as e:
            error = f"An unexpected error occurred: {e}"
            
    return render_template('index.html', weather_data=weather_data, error=error)

if __name__ == '__main__':
    app.run(debug=True)
