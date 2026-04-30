import time
import requests
import subprocess
import random
import os
import queue
import json
import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import threading

from vosk import Model, KaldiRecognizer
from avatar import run_avatar, set_talking

MODEL = "gemma3:4b"
OLLAMA_URL = "http://localhost:11434/api/generate"
VOICE_MODEL = "en_US-lessac-medium.onnx"

WAKE_WORD = "hey michael"

q = queue.Queue()

vosk_model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(vosk_model, 16000)


def callback(indata, frames, time, status):
	if status:
		print(status)

	q.put(bytes(indata))
 
 
def listen():

	print("\nWaiting for wake word...\n")

	while True:

		data = q.get()

		# LIVE recognition (updates constantly)
		partial = json.loads(recognizer.PartialResult())
		partial_text = partial.get("partial", "")

		if partial_text:
			print("hearing:", partial_text)

		# FINAL sentence recognition
		if recognizer.AcceptWaveform(data):

			result = json.loads(recognizer.Result())
			text = result.get("text", "").strip().lower()

			if text == "":
				continue

			print("heard final:", text)

			if WAKE_WORD not in text:
				continue

			print("Wake word detected")

			command = text.replace(WAKE_WORD, "", 1).strip()

			if command == "":
				return "hello"

			print("You:", command)

			return command

def load_file(filename):

	if not os.path.exists(filename):
		return ""

	with open(filename, "r", encoding="utf-8") as f:
		return f.read()


personality = load_file("personality.txt")

quotes = []
if os.path.exists("quotes.txt"):
	with open("quotes.txt", "r", encoding="utf-8") as f:
		quotes = [line.strip() for line in f if line.strip()]


def build_prompt(user_input):

	sampled_quotes = random.sample(quotes, min(5, len(quotes))) if quotes else []

	prompt = f"""
You are a chaotic person.
IMPORTANT RULES:
- Only respond using plain letters and spaces.
- Do NOT use emojis.
- Do NOT use special characters.
- Do NOT use symbols like * ! ? . , : ; ' " - ( ) [ ].
- Write like normal speech.
- Write in a casual, converstional style.
- Short sentences are preferred, unless asked a question.

Core personality:
{personality}

Speaking examples:
{chr(10).join(sampled_quotes)}

User: {user_input}
Michael:
"""

	return prompt


def generate_response(prompt):

	try:

		response = requests.post(
			OLLAMA_URL,
			json={
				"model": MODEL,
				"prompt": prompt,
				"stream": False,
				"options": {
					"num_predict": 120,
					"temperature": 0.7
				}
			}
		)

		return response.json().get("response", "")

	except Exception as e:
		return f"Error contacting Ollama: {e}"


import time

def speak(text):

	fd, path = tempfile.mkstemp(suffix=".wav")
	os.close(fd)

	try:

		# generate speech
		subprocess.run(
			[
				"piper",
				"--model",
				VOICE_MODEL,
				"--output_file",
				path
			],
			input=text.encode(),
			check=True
		)

		# load audio
		data, samplerate = sf.read(path)

		player = subprocess.Popen(["afplay", path])

		chunk = 1024

		for i in range(0, len(data), chunk):

			audio_chunk = data[i:i+chunk]

			volume = np.linalg.norm(audio_chunk)
			# SENSITIVTY TUNING
			if volume > 0.005:
				set_talking(True)
			else:
				set_talking(False)

			time.sleep(chunk / samplerate)

		player.wait()

	finally:

		set_talking(False)

		if os.path.exists(path):
			os.remove(path)
   
   
def ai_loop():

	print("\nAI Ready\n")

	with sd.RawInputStream(
		samplerate=16000,
		blocksize=8000,
		dtype="int16",
		channels=1,
		callback=callback
	):

		while True:

			user_input = listen()

			if user_input.lower() == "exit":
				break

			prompt = build_prompt(user_input)

			response = generate_response(prompt)

			print("\nAI:", response, "\n")

			speak(response)


def main():

	# run AI in background thread
	threading.Thread(target=ai_loop, daemon=True).start()

	# run pygame avatar in main thread (required on macOS)
	run_avatar()


if __name__ == "__main__":
	main()

