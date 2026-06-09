import pyaudio

p = pyaudio.PyAudio()
info = p.get_host_api_info_by_index(0)
numdevices = info.get("deviceCount")

print("사용 가능한 오디오 입력 장치 목록:")
for i in range(0, numdevices):
    device_info = p.get_device_info_by_host_api_device_index(0, i)
    # 입력(Input) 장치만 확인
    if (device_info.get("maxInputChannels")) > 0:
        print(
            f"Index {i} - {device_info.get('name')} (입력 채널: {device_info.get('maxInputChannels')})"
        )

p.terminate()
