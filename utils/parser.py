import re
import pandas as pd

dialogue_pattern  = re.compile(r'(\[\d{2}:\d{2}\]) ([^\n]+)\n\xa0+(.*)')
sign_pattern = re.compile(r'^SIGN\s+(.+)$', re.MULTILINE)

data = {
	"timestamp": [],
	"speaker": [],
	"dialogue": [],
	"type": [],
}

with open("season-1.txt", 'rt', encoding='utf-8') as file:
	content = file.read()
	for ts, speaker, dialogue in dialogue_pattern.findall(content):		
		data['timestamp'].append(ts)
		data['speaker'].append(speaker.strip())
		data['dialogue'].append(dialogue.strip())
		data['type'].append("dialogue")

	for sign_text in sign_pattern.findall(content):
		data['timestamp'].append("")
		data['speaker'].append("SIGN")
		data['dialogue'].append(sign_text.strip())
		data['type'].append("sign")

df = pd.DataFrame(data)
print(df.head())
