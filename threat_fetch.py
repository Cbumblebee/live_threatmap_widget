import dshield
import requests
import plotly.express as px
import pandas as pd

TOPLIMIT=50 # limit of attack-ips fetched at once

def create_interactive_map(df):
    # This creates a globe where each attack is a bubble
    fig = px.scatter_geo(
        df,
        lat="Latitude",
        lon="Longitude",
        hover_name="IP",
        hover_data=["City", "Country", "Attacks"],
        size="Attacks", # Larger dots for more frequent attackers
        projection="natural earth",
        title="Global Attack Origins (DShield Top 100 IPs)",
        template="plotly_dark"
    )
    fig.show()
def save_map_image(df, filename="attack_map.png"):
    fig = px.scatter_geo(
        df,
        lat="Latitude",
        lon="Longitude",
        size="Attacks",
        projection="equirectangular",  # Better for flat Conky widgets
        template="plotly_dark"
    )

    # Clean up the UI for a widget look
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',  # Sets the "canvas" to transparent
        geo=dict(
            landcolor="rgb(70, 70, 70)",  # Slightly lighter gray
            oceancolor="rgba(0,0,0,0)",  # Transparent ocean
            showocean=True,
            lakecolor="rgb(50, 50, 50)",
            projection_scale=1.2  # Zoom in slightly
        )
    )

    # Save as a transparent PNG
    fig.write_image(filename, width=800, height=400)


def get_ip_info(ip):
    """example
    { 'status': "success",
      'country': 'Netherlands',
      'countryCode': 'NL',
      'region': 'NH',
      'regionName': 'North Holland',
      'city': 'Amsterdam',
      'zip': '1047',
      'lat': 52.3667,
      'lon': 4.9,
      'timezone': 'Europe/Amsterdam',
      'isp': 'Microsoft Corporation',
      'org': 'Microsoft Azure Cloud (westeurope)',
      'as': 'AS8075 Microsoft Corporation',
      'query': '13.94.254.200'
    }
    """
    res = requests.get("http://ip-api.com/json/"+ip).json()
    return res["city"], res["country"], res["lat"], res["lon"]

# Loading JSON data
def get_coordinates(data_arr):
    map_data = []

    for data in data_arr:
        ip = data["source"]
        attacks = data["targets"]
        city, country, lat, lon = get_ip_info(ip)
        map_data.append({
            "IP": ip,
            "City": city,
            "Country": country,
            "Latitude": float(lat),
            "Longitude": float(lon),
            "Attacks": attacks,
        })

    return pd.DataFrame(map_data) #single line that lua can parse


if __name__ == '__main__':
    #srcs = dshield.sources()
    """ will give you:
    - ip: source ip address of the attacker
    - attacks: number of unique targets being hit
    - count: total num of packets/log entries recorded from this ip; total volume of traffic
    - firstseen: first time ip was reported
    - lastseen: recent time a sensor recorded interaction w this ip
    """
    ips = dshield.topips(limit=TOPLIMIT)
    """will give you:
    - rank: out of all currently tracked ips, this is the one with the n-th activity level
    - source: source ip address of the attacker
    - reports: how many flag reports by sensor by this ip address
    - targets: ?
    """

    # create_interactive_map(attacks) will open a plot, which is interactive
    attacks = get_coordinates(ips)
    save_map_image(attacks)


    info = dshield.infocon(return_format=dshield.JSON)
    """will give you:
    status: 
        green (usual threat level)
        yellow (significant threat)
        orange (major disruption, high risk)
        red (massive global exploits)
    """