T = {
 "en": dict(title="AgriPredict AI", sub="Multimodal Intelligent Farming Decision Support", analyze="Analyze my farm", history="History", plant="Plant Doctor",
   state="State", district="District", taluka="Taluka", village="Village", temp="Temperature (C)", rain="Rainfall (mm/season)", hum="Humidity (%)", ph="Soil pH",
   crop="Crop I plan to grow", best="Best-fit crop", score="Smart Farm Score", report="Download PDF report", whatif="What-if simulator", run="Run simulation"),
 "mr": dict(title="AgriPredict AI", sub="बहुविध बुद्धिमान शेती निर्णय सहाय्य प्रणाली", analyze="माझ्या शेताचे विश्लेषण करा", history="इतिहास", plant="प्लांट डॉक्टर",
   state="राज्य", district="जिल्हा", taluka="तालुका", village="गाव", temp="तापमान (C)", rain="पाऊस (मिमी/हंगाम)", hum="आर्द्रता (%)", ph="मातीचा pH",
   crop="मी पिकवू इच्छित पीक", best="सर्वोत्तम पीक", score="स्मार्ट फार्म स्कोअर", report="PDF अहवाल डाउनलोड करा", whatif="व्हॉट-इफ सिम्युलेटर", run="सिम्युलेशन चालवा"),
 "hi": dict(title="AgriPredict AI", sub="बहुविध बुद्धिमान खेती निर्णय सहायता प्रणाली", analyze="मेरे खेत का विश्लेषण करें", history="इतिहास", plant="प्लांट डॉक्टर",
   state="राज्य", district="जिला", taluka="तहसील", village="गाँव", temp="तापमान (C)", rain="वर्षा (मिमी/मौसम)", hum="आर्द्रता (%)", ph="मिट्टी का pH",
   crop="जो फसल उगाना चाहते हैं", best="सबसे उपयुक्त फसल", score="स्मार्ट फार्म स्कोर", report="PDF रिपोर्ट डाउनलोड करें", whatif="व्हाट-इफ सिमुलेटर", run="सिमुलेशन चलाएँ"),
}
def tr(lang): return lambda k: T.get(lang, T["en"]).get(k, T["en"].get(k, k))
