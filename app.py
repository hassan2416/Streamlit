import streamlit as st
from PIL import Image
import piexif
import exifread
import folium
from streamlit_folium import st_folium

st.title("App Streamlit")

# ==============================
# 1. Charger l'image
# ==============================
uploaded_file = st.file_uploader("Choisir une image", type=["jpg", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, width="stretch")

    # ==============================
    # 2. EXIF avec Pillow (getexif)
    # ==============================
    st.subheader(" EXIF avec getexif() (Pillow)")

    exif_data = image.getexif()

    if exif_data:
        for tag, value in exif_data.items():
            st.write(f"{tag} : {value}")
    else:
        st.write("Aucune donnée EXIF")

    # ==============================
    # 3. EXIF avec ExifRead
    # ==============================
    st.subheader("EXIF avec ExifRead (détaillé)")

    uploaded_file.seek(0)  
    tags = exifread.process_file(uploaded_file)

    if tags:
        for tag in tags.keys():
            st.write(f"{tag} : {tags[tag]}")
    else:
        st.write("Aucune donnée EXIF détaillée")

    # ==============================
    # 4. Formulaire modification EXIF
    # ==============================
    st.subheader("Modifier les métadonnées")

    auteur = st.text_input("Auteur")
    description = st.text_input("Description")

    # ==============================
    # 5. GPS
    # ==============================
    st.subheader("Ajouter coordonnées GPS")

    lat = st.number_input("Latitude", value=11.8251)
    lon = st.number_input("Longitude", value=42.5903)

    def deg_to_dms(deg):
        d = int(deg)
        m = int((deg - d) * 60)
        s = int(((deg - d) * 60 - m) * 60)
        return ((d,1), (m,1), (s,1))

    # ==============================
    # 6. Enregistrer modifications
    # ==============================
    if st.button("Enregistrer modifications"):

        exif_dict = {"0th":{}, "Exif":{}, "GPS":{}}

        # Auteur et description
        exif_dict["0th"][piexif.ImageIFD.Artist] = auteur
        exif_dict["0th"][piexif.ImageIFD.ImageDescription] = description

        # GPS
        gps_ifd = {
            piexif.GPSIFD.GPSLatitude: deg_to_dms(lat),
            piexif.GPSIFD.GPSLongitude: deg_to_dms(lon),
            piexif.GPSIFD.GPSLatitudeRef: 'N',
            piexif.GPSIFD.GPSLongitudeRef: 'E',
        }

        exif_dict["GPS"] = gps_ifd

        exif_bytes = piexif.dump(exif_dict)

        image.save("image_modifiee.jpg", exif=exif_bytes)

        st.success(" Image modifiée enregistrée sous 'image_modifiee.jpg'")

    # ==============================
    # 7. Carte position actuelle
    # ==============================
    st.subheader(" Localisation actuelle")

    m = folium.Map(location=[lat, lon], zoom_start=6)
    folium.Marker([lat, lon], tooltip="Position actuelle").add_to(m)

    st_folium(m, width=700)

# ==============================
# 8. Carte POI (voyages / rêves)
# ==============================
st.subheader("Mes lieux visités / destinations")

locations = [
    {"nom": "Djibouti", "lat": 11.8251, "lon": 42.5903},
    {"nom": "Paris", "lat": 48.8566, "lon": 2.3522},
    {"nom": "Dubai", "lat": 25.2048, "lon": 55.2708},
]

m2 = folium.Map(location=[11.8, 42.5], zoom_start=3)

points = []

for loc in locations:
    folium.Marker([loc["lat"], loc["lon"]], tooltip=loc["nom"]).add_to(m2)
    points.append([loc["lat"], loc["lon"]])

# Ligne entre les points
folium.PolyLine(points).add_to(m2)

st_folium(m2, width=700)
