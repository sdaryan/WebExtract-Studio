# WebExtract Studio 1.0.0 · हिन्दी

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## अनुमति प्राप्त पृष्ठों से डेटा निकालें

फ़ारसी इंटरफ़ेस में स्थिर HTML तालिका या सूची की पंक्तियाँ चुनें। फ़ील्ड देखकर Excel, CSV या JSONL में सहेजें। SQLite हर पृष्ठ की प्रगति सहेजता है और दोहराव हटाता है। निर्धारित काम तभी चलते हैं जब ऐप खुला हो।

## इंस्टॉल करें और जाँचें

**1.** विश्वसनीय रिपॉज़िटरी से स्रोत कोड डाउनलोड करके फ़ाइलें निकालें। मुख्य फ़ोल्डर में Python 3.11 का वर्चुअल वातावरण बनाएँ।

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

वातावरण सक्रिय करें और तय संस्करणों वाले पैकेज तथा ब्राउज़र इंस्टॉल करें। पहली बार इंटरनेट चाहिए। स्थानीय डेमो के लिए ऐसा फ़ोल्डर चुनें जो अभी मौजूद न हो।

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** डेमो में तीन अलग रिकॉर्ड मिलेंगे। पहला आदेश इंटरफ़ेस खोलता है। दूसरे आदेश का उपयोग केवल रुका हुआ काम उसी प्रोजेक्ट और आउटपुट फ़ोल्डर के साथ फिर शुरू करने के लिए करें।

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

पहुँच की सीमाओं और robots के नियमों का पालन करें। बैकअप एन्क्रिप्ट नहीं होते। बाहरी मॉडल को डेटा भेजने के लिए स्पष्ट अनुमति चाहिए। Windows पर स्वीकृति परीक्षण बाकी है।

> [!WARNING]
> ⚠️ **अस्वीकरण और व्यावसायिक उपयोग की शर्तें:**
> यह स्वतंत्र व्यक्तिगत परियोजना केवल शिक्षा, विज्ञान और शोध के लिए बनाई गई है। किसी भी व्यावसायिक उपयोग, औद्योगिक पुनरुत्पादन या लाभकारी प्रणाली में इस्तेमाल के लिए मूल प्रकाशक और स्रोत स्वामी की पूर्व, स्पष्ट लिखित अनुमति अनिवार्य है। शोध से इतर उपयोग या अनधिकृत व्यावसायीकरण के लिए विकासकर्ता उत्तरदायी नहीं है।
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
