
vosk_model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(vosk_model, 16000)


def callback(indata, frames, time, status):
	if status:
		print(status)

	print("mic is working")  # DEBUG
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

