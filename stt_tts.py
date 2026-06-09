import requests
import datetime
import os
import json
import wave
import pyaudio
from pydub import AudioSegment
import simpleaudio as sa

CLIENT_ID = "99f224p6u6"
CLIENT_SECRET = "HJp1jH57poRVD7tcpELbmyPXwRpFr2fSm4tBwD01"

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
RECORD_SECONDS = 5
TEMP_AUDIO_FILE = "temp_query.wav"
TTS_OUTPUT_FILE = "response_audio.mp3"


def recognize_speech(file_path, lang="Kor"):
    print("\n1. STT 시작...")
    url = f"https://naveropenapi.apigw.ntruss.com/recog/v1/stt?lang={lang}"

    try:
        if os.path.getsize(file_path) < 1000:
            print("   -> 오류: 녹음 파일 크기가 너무 작습니다. 다시 시도해주세요.")
            return None

        with open(file_path, "rb") as data:
            headers = {
                "X-NCP-APIGW-API-KEY-ID": CLIENT_ID,
                "X-NCP-APIGW-API-KEY": CLIENT_SECRET,
                "Content-Type": "application/octet-stream",
            }
            response = requests.post(url, data=data, headers=headers)
            rescode = response.status_code

            if rescode == 200:
                result = json.loads(response.text)
                recognized_text = result.get("text", "")
                print(f"   -> 인식 결과: '{recognized_text}'")
                return recognized_text
            else:
                print(f"   -> STT 오류 ({rescode}): {response.text}")
                return None
    except FileNotFoundError:
        print(f"   -> 오류: 음성 파일 '{file_path}'을 찾을 수 없습니다.")
        return None
    except Exception as e:
        print(f"   -> STT 처리 오류: {e}")
        return None


def process_query(query_text):
    if not query_text:
        return "죄송합니다. 질문 내용을 인식하지 못했습니다."

    now = datetime.datetime.now()
    response_text = ""

    weekday_map = {
        0: "월요일",
        1: "화요일",
        2: "수요일",
        3: "목요일",
        4: "금요일",
        5: "토요일",
        6: "일요일",
    }

    if "시간" in query_text or "몇시" in query_text or "시각" in query_text:
        hour_24 = now.hour
        minute = now.minute

        ampm = "오전" if 0 <= hour_24 < 12 else "오후"

        hour_12 = hour_24 % 12
        if hour_12 == 0:
            hour_12 = 12

        if minute == 0:
            minute_str = "정각"
        else:
            minute_str = f"{minute}분"

        response_text = f"현재 시각은 {ampm} {hour_12}시 {minute_str}입니다."

    elif (
        "날짜" in query_text
        or "오늘이" in query_text
        or "며칠" in query_text
        or "요일" in query_text
    ):
        year = now.year
        month = now.month
        day = now.day
        korean_weekday = weekday_map[now.weekday()]

        current_date_str = f"오늘은 {year}년 {month}월 {day}일 {korean_weekday}입니다."

        response_text = current_date_str

    else:
        response_text = f"'{query_text}'라고 하셨습니다. 시간이나 날짜 질문만 처리할 수 있습니다. 다시 물어봐 주세요."

    print(f"\n2. 응답 텍스트 생성: '{response_text}'")
    return response_text


def synthesize_speech(text_to_speak, output_file):
    print("3. TTS 시작...")

    url = "https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts"

    data = {
        "speaker": "nara",
        "volume": "0",
        "speed": "0",
        "pitch": "0",
        "text": text_to_speak,
        "format": "mp3",
    }

    headers = {
        "X-NCP-APIGW-API-KEY-ID": CLIENT_ID,
        "X-NCP-APIGW-API-KEY": CLIENT_SECRET,
        "Content-Type": "application/x-www-form-urlencoded",
    }

    try:
        response = requests.post(url, data=data, headers=headers)
        rescode = response.status_code

        if rescode == 200:
            print(f"   -> TTS 성공: MP3 파일 저장 완료 ('{output_file}')")
            response_body = response.content
            with open(output_file, "wb") as f:
                f.write(response_body)
            return True
        else:
            print(f"   -> TTS 오류 코드: {rescode}")
            print(f"   -> 응답 본문: {response.text}")
            return False
    except Exception as e:
        print(f"   -> TTS 처리 오류: {e}")
        return False


def record_audio(output_filename):
    print(f"\n녹음을 시작합니다. 질문을 {RECORD_SECONDS}초 안에 말씀해주세요.")
    p = pyaudio.PyAudio()
    USB_MICROPHONE_INDEX = 1

    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK,
        input_device_index=USB_MICROPHONE_INDEX,
    )

    frames = []

    try:
        for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)

    except Exception as e:
        print(f"녹음 중 오류 발생: {e}")

    print("녹음이 완료되었습니다.")

    stream.stop_stream()
    stream.close()
    p.terminate()

    try:
        wf = wave.open(output_filename, "wb")
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b"".join(frames))
        wf.close()
        print(f"   -> 녹음 파일 저장: '{output_filename}'")
        return True
    except Exception as e:
        print(f"   -> 파일 저장 오류: {e}")
        return False


def play_audio(file_path):
    print("\n4. 음성 출력 시작...")
    try:
        audio = AudioSegment.from_file(file_path, format="mp3")

        play_obj = sa.play_buffer(
            audio.raw_data,
            num_channels=audio.channels,
            bytes_per_sample=audio.sample_width,
            sample_rate=audio.frame_rate,
        )
        play_obj.wait_done()

        print("   -> 음성 재생 완료.")
    except FileNotFoundError:
        print(
            f"   -> 오류: FFmpeg이 설치되지 않았거나 경로에 없습니다. 설치 후 다시 시도해 주세요."
        )
    except Exception as e:
        print(f"   -> 음성 재생 오류: {e}")


if __name__ == "__main__":
    if os.path.exists(TEMP_AUDIO_FILE):
        os.remove(TEMP_AUDIO_FILE)
    if os.path.exists(TTS_OUTPUT_FILE):
        os.remove(TTS_OUTPUT_FILE)

    if record_audio(TEMP_AUDIO_FILE):
        recognized_query = recognize_speech(TEMP_AUDIO_FILE)

        if recognized_query:
            response_text = process_query(recognized_query)

            if synthesize_speech(response_text, TTS_OUTPUT_FILE):
                play_audio(TTS_OUTPUT_FILE)

        if os.path.exists(TEMP_AUDIO_FILE):
            os.remove(TEMP_AUDIO_FILE)
