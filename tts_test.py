import os
import sys
import urllib
import urllib2

reload(sys)
sys.setdefaultencoding("utf-8")
client_id = "YOUR_CLIENT_ID"
client_secret = "YOUR_CLIENT_SECRET"
text = unicode("반갑습니다 네이버")
speaker = "nara"
speed = "0"
volume = "0"
pitch = "0"
fmt = "mp3"
val = {
    "speaker": speaker,
    "volume": volume,
    "speed": speed,
    "pitch": pitch,
    "text": text,
    "format": fmt,
}
data = urllib.urlencode(val)
url = "https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts"
headers = {"X-NCP-APIGW-API-KEY-ID": client_id, "X-NCP-APIGW-API-KEY": client_secret}
request = urllib2.Request(url, data, headers)
response = urllib2.urlopen(request)
rescode = response.getcode()
if rescode == 200:
    print("TTS mp3 save")
    response_body = response.read()
    with open("1111.mp3", "wb") as f:
        f.write(response_body)
else:
    print("Error Code:" + rescode)
