import streamlit as st
from gtts import gTTS
import tensorflow as tf
from PIL import Image
import numpy as np
import requests
import os

API_KEY = "59705752fedc4442bdb80915252009"

model = tf.keras.models.load_model("model.h5")

class_names = [
    "Apple Scab", "Apple Black Rot", "Apple Cedar Rust", "Healthy Apple",
    "Blueberry Healthy", "Cherry Powdery Mildew", "Corn Cercospora Leaf Spot Gray Leaf Spot",
    "Corn Common Rust", "Corn Northern Leaf Blight", "Healthy Corn", "Grape Black Rot",
    "Grape Esca (Black Measles)", "Grape Leaf Blight (Isariopsis Leaf Spot)", "Healthy Grape",
    "Orange Huanglongbing (Citrus Greening)", "Peach Bacterial Spot", "Healthy Peach",
    "Pepper Bell Bacterial Spot", "Healthy Pepper Bell", "Potato Early Blight",
    "Potato Late Blight", "Healthy Potato", "Strawberry Leaf Scorch", "Healthy Strawberry",
    "Tomato Bacterial Spot", "Tomato Early Blight", "Tomato Late Blight",
    "Tomato Leaf Mold", "Tomato Septoria Leaf Spot", "Tomato Spider Mites Two-spotted Spider Mite",
    "Tomato Target Spot", "Tomato Yellow Leaf Curl Virus", "Tomato Mosaic Virus",
    "Healthy Tomato", "Corn Common Rust", "Corn Gray Leaf Spot",
    "Cherry Healthy", "Grape Healthy", "Potato Healthy"
]

recommendations = {
    "Apple Scab": {
        "English": "Apply fungicide weekly and remove infected leaves. Ensure good air circulation around trees.",
        "Hindi": "साप्ताहिक फंगीसाइड लगाएँ और संक्रमित पत्तियाँ हटाएँ। पेड़ों के आस-पास अच्छी हवादारी सुनिश्चित करें।"
    },
    "Apple Black Rot": {
        "English": "Prune infected branches and spray fungicide early in the season. Avoid overhead watering.",
        "Hindi": "संक्रमित शाखाओं को काटें और मौसम की शुरुआत में फंगीसाइड का छिड़काव करें। ऊपर से पानी देने से बचें।"
    },
    "Healthy Apple": {
        "English": "Your apple crop looks healthy. Maintain regular watering and fertilization.",
        "Hindi": "आपकी सेब की फ़सल स्वस्थ है। नियमित सिंचाई और उर्वरक लगाएं।"
    },
    "Cherry Healthy": {
        "English": "Your cherry crop is healthy. Keep monitoring for pests and diseases regularly.",
        "Hindi": "आपकी चेरी की फ़सल स्वस्थ है। कीट और रोगों की नियमित निगरानी करें।"
    },
    "Tomato Bacterial Spot": {
        "English": "Apply copper-based fungicides and practice crop rotation. Remove infected debris.",
        "Hindi": "तांबे आधारित फंगीसाइड लगाएं और फसल चक्रीकरण अपनाएं। संक्रमित मलबा हटाएं।"
    },
    "Tomato Early Blight": {
        "English": "Use fungicides and avoid overhead watering. Remove diseased leaves promptly.",
        "Hindi": "फंगीसाइड का उपयोग करें और ऊपर से पानी देने से बचें। संक्रमित पत्तियाँ तुरंत हटाएं।"
    },
    "Tomato Late Blight": {
        "English": "Apply fungicide sprays regularly, especially before rainy season. Destroy infected plants.",
        "Hindi": "बारिश के मौसम से पहले नियमित फंगीसाइड छिड़काव करें। संक्रमित पौधों को नष्ट करें।"
    },
    "Healthy Tomato": {
        "English": "Your tomato crop looks healthy, continue good farming practices.",
        "Hindi": "आपकी टमाटर की फ़सल स्वस्थ है, अच्छी कृषि प्रथाएं जारी रखें।"
    },
    # Add more detailed recommendations as needed for other classes...
}

shops = [
    {"name": "AgriShop 1", "address": "Market Road, City A", "contact": "1234567890"},
    {"name": "Fertilizer Hub", "address": "Central Street, City B", "contact": "0987654321"},
    {"name": "Pesticide Plus", "address": "Green Lane, City A", "contact": "1122334455"},
]

def prepare_image(image, target_size=(224, 224)):
    img = Image.open(image).convert('RGB')
    img = img.resize(target_size)
    img_array = np.array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def get_weather(api_key, city):
    try:
        url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        temp = data['current']['temp_c']
        humidity = data['current']['humidity']
        condition = data['current']['condition']['text']
        return temp, humidity, condition
    except Exception:
        return None, None, None

st.title("Desi AI Agri Advisor 🌾")

language = st.selectbox("Choose Language / भाषा चुनें", ["English", "Hindi"])
city = st.text_input("Enter City for Weather Info (e.g. Delhi, Mumbai)")
crop = st.text_input("Enter Crop Name / फ़सल का नाम दर्ज करें")
image = st.file_uploader("Upload Crop Image / फ़सल की तस्वीर अपलोड करें", type=["jpg", "png", "jpeg"])

if city:
    temp, humidity, weather_desc = get_weather(API_KEY, city)
    if temp is not None:
        st.write(f"Temperature: {temp} °C")
        st.write(f"Humidity: {humidity} %")
        st.write(f"Weather: {weather_desc}")
        if humidity > 80:
            st.warning("High humidity detected: Risk of fungal diseases increased.")
    else:
        st.warning("Could not fetch weather data for the city. Check city name or try again later.")

if st.button("Get Recommendation / सिफ़ारिश प्राप्त करें"):
    if crop and image:
        st.write(f"Processing your {crop} crop...")

        img = prepare_image(image)
        predictions = model.predict(img)
        predicted_index = np.argmax(predictions)
        detected_disease = class_names[predicted_index]

        st.write(f"Detected Disease / पता चला रोग: {detected_disease}")

        advice = recommendations.get(detected_disease, {
            "English": "No advice available for this disease.",
            "Hindi": "इस रोग के लिए कोई सलाह उपलब्ध नहीं है।"
        })
        recommendation = advice["English"] if language == "English" else advice["Hindi"]

        st.subheader("Recommendation / सिफ़ारिश:")
        st.write(recommendation)

        st.subheader("Nearby Agricultural Shops")
        for shop in shops:
            st.write(f"**{shop['name']}** - {shop['address']} - Contact: {shop['contact']}")

        tts = gTTS(text=recommendation, lang='en' if language == "English" else 'hi')
        tts.save("recommendation.mp3")
        st.audio("recommendation.mp3")
    else:
        st.warning("⚠️ Please enter crop name and upload image first.")
