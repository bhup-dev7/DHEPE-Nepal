CONDITIONS = {
    "copd": (
        "Chronic obstructive pulmonary disease (COPD)",
        "दीर्घ अवरोधात्मक फोक्सो रोग (सीओपीडी)",
    ),
    "hypertension": ("Hypertension", "उच्च रक्तचाप"),
    "type-2-diabetes": ("Type 2 diabetes", "टाइप २ मधुमेह"),
    "alcohol-related-liver-disease": (
        "Alcohol-related liver disease",
        "मदिरासँग सम्बन्धित कलेजो रोग",
    ),
    "alcohol-dependence": ("Alcohol dependence syndrome", "मदिरा निर्भरता सिन्ड्रोम"),
    "chronic-kidney-disease": ("Chronic kidney disease", "दीर्घ मिर्गौला रोग"),
    "pneumonia": ("Pneumonia", "निमोनिया"),
}
AUDIENCES = {
    "patients": ("Patients", "बिरामी"),
    "caregivers": ("Caregivers", "हेरचाहकर्ता"),
    "health-workers": ("Health workers", "स्वास्थ्यकर्मी"),
    "institutions": ("Healthcare institutions", "स्वास्थ्य संस्था"),
}
FORMATS = {
    "illustrated": ("Illustrated health guide", "सचित्र स्वास्थ्य मार्गदर्शिका"),
    "fiction": ("Fictional learning story", "काल्पनिक सिकाइ कथा"),
    "outreach": ("Lung health collection", "फोक्सोको स्वास्थ्यसम्बन्धी सामग्री"),
    "worksheet": ("Worksheet", "अभ्यास फाराम"),
    "poster": ("Poster", "पोस्टर"),
    "training": ("Training", "तालिम"),
    "presentation": ("Presentation", "प्रस्तुति"),
    "publication": ("Publication", "प्रकाशन"),
    "leaflet": ("Leaflet", "पर्चा"),
    "article": ("Article", "लेख"),
    "video": ("Video", "भिडियो"),
    "audio": ("Audio", "अडियो"),
    "pdf": ("PDF", "पीडीएफ"),
    "graphic": ("Infographic", "चित्र सामग्री"),
    "handout": ("Patient handout", "बिरामीका लागि पर्चा"),
    "guide": ("Caregiver guide", "हेरचाह निर्देशिका"),
    "professional": ("Health worker resource", "स्वास्थ्यकर्मी सामग्री"),
}
SECTIONS = {
    "overview": ("Understanding the condition", "रोगबारे बुझौँ"),
    "causes": ("Causes", "कारण"),
    "risks": ("Risk factors", "जोखिमका कारक"),
    "prevention": ("Prevention", "रोकथाम"),
    "diagnosis": ("Diagnosis", "रोगको पहिचान"),
    "investigations": ("Tests", "जाँचहरू"),
    "treatment": ("Treatment", "उपचार"),
    "medicines": ("Medicines", "औषधि"),
    "nutrition": ("Nutrition", "खानपान"),
    "activity": ("Physical activity", "शारीरिक गतिविधि"),
    "monitoring": ("Monitoring", "निगरानी"),
    "complications": ("Complications", "जटिलता"),
    "symptoms": ("Symptoms", "लक्षण"),
    "daily": ("Daily care", "दैनिक हेरचाह"),
    "discharge": ("Hospital care and discharge", "अस्पताल र डिस्चार्ज"),
    "followup": ("Follow-up", "पुनः जाँच"),
    "help": ("When and where to get help", "कहिले र कहाँ सहयोग लिने"),
    "family": ("Caregiver guidance", "हेरचाहकर्ताका लागि"),
    "faq": ("Common questions", "सामान्य प्रश्न"),
}
LANG = [("en", "English"), ("ne", "नेपाली")]


def choices(d):
    return [(key, value[0]) for key, value in d.items()]


PAGES = {
    "about": (
        "About DHEPE Nepal",
        "डीएचईपीई नेपालबारे",
        "Digital Health Education for Patient Empowerment is a proposed HCAN programme under Swasthya Gyan. It brings together patient and caregiver education, locally adapted resources, a shared paper plan and supervised health worker learning. The goal is to help people ask questions and use the information agreed with their care team.",
        "स्वास्थ्य ज्ञान अन्तर्गत एचसीएएनले प्रस्ताव गरेको यस कार्यक्रमले बिरामी र परिवारका लागि शिक्षा, स्थानीय सामग्री, साझा कागजी योजना र स्वास्थ्यकर्मीको व्यावहारिक सिकाइ जोड्छ। यसको लक्ष्य प्रश्न सोध्न र उपचार टोलीसँग तय गरेका कुरा बुझ्न सहयोग गर्नु हो।",
    ),
    "about-hcan": (
        "About HCAN",
        "एचसीएएनबारे",
        "Health Care Association of Nepal (HCAN) is a youth-led nonprofit founded in 2023. Our vision is Health Without Barriers. We work with communities on health education, screening, referral and health worker training.",
        "हेल्थ केयर एसोसिएसन अफ नेपाल (एचसीएएन) सन् २०२३ मा स्थापित युवाको नेतृत्वमा रहेको गैरनाफामूलक संस्था हो। हाम्रो दृष्टि अवरोधरहित स्वास्थ्य हो। हामी समुदायसँग स्वास्थ्य शिक्षा, जाँच, प्रेषण र स्वास्थ्यकर्मी तालिममा काम गर्छौँ।",
    ),
    "privacy": (
        "Privacy policy",
        "गोपनीयता नीति",
        "Public reading requires no account. The contact form stores your message, topic, consent, time and optional reply address for authorised staff. Staff sign-ins are logged. Security cookies protect forms and sessions. A language cookie remembers your choice for 180 days. Print tools send no entries to us. Contact HCAN for correction or removal. Retention terms await institutional approval.",
        "पढ्न खाता चाहिँदैन। सम्पर्क फाराममा सन्देश, विषय, सहमति, समय र इच्छाअनुसार इमेल सुरक्षित हुन्छ। अधिकृत कर्मचारीले मात्र हेर्न सक्छन्। कर्मचारी प्रवेशको अभिलेख रहन्छ। सुरक्षाका लागि कुकी प्रयोग हुन्छ। तपाईंले छानेको भाषा १८० दिनसम्म कुकीमा राखिन्छ। छाप्ने फारामका विवरण हामीलाई आउँदैनन्। सच्याउन वा हटाउन सम्पर्क गर्नुहोस्। भण्डारण अवधि स्वीकृत हुन बाँकी छ।",
    ),
    "terms": (
        "Terms of use",
        "प्रयोगका सर्त",
        "Use this site for general education. Keep source and review information with printed resources. Do not submit patient records or use this site for urgent requests. Programme descriptions indicate their current status.",
        "यो साइट सामान्य शिक्षाका लागि हो। छाप्दा स्रोत र समीक्षा विवरण राख्नुहोस्। बिरामीको अभिलेख वा आकस्मिक अनुरोध नपठाउनुहोस्। कार्यक्रमको स्थिति हेर्नुहोस्।",
    ),
    "accessibility": (
        "Accessibility statement",
        "पहुँचसम्बन्धी जानकारी",
        "Use the language switch, keyboard navigation, browser zoom or the print controls. We aim to meet WCAG 2.2 AA. Please report any barrier and include the page title.",
        "भाषा बदल्नुहोस्, किबोर्ड प्रयोग गर्नुहोस्, अक्षर ठूलो बनाउनुहोस् वा पृष्ठ छाप्नुहोस्। हाम्रो लक्ष्य WCAG 2.2 AA हो। कठिनाइ भए पृष्ठको शीर्षकसहित जानकारी दिनुहोस्।",
    ),
    "disclaimer": (
        "Medical disclaimer",
        "स्वास्थ्य सूचनाको सीमा",
        "DHEPE Nepal provides general health education and information. It does not replace professional medical advice, diagnosis or treatment. Always consult a qualified healthcare professional regarding your individual health needs.",
        "डीएचईपीई नेपालले सामान्य स्वास्थ्य शिक्षा र जानकारी दिन्छ। यसले चिकित्सकीय सल्लाह, निदान वा उपचारको स्थान लिँदैन। आफ्नो स्वास्थ्यबारे योग्य स्वास्थ्यकर्मीसँग परामर्श गर्नुहोस्।",
    ),
    "urgent-help": (
        "Urgent help",
        "तत्काल सहयोग",
        "For an emergency, contact local emergency services or go to the nearest emergency department. This website cannot arrange emergency care. Do not wait for a reply to a message.",
        "आकस्मिक अवस्थामा स्थानीय आपत्कालीन सेवामा सम्पर्क गर्नुहोस् वा नजिकको आकस्मिक कक्षमा जानुहोस्। यो वेबसाइटले आकस्मिक सेवा दिन सक्दैन। सन्देशको जवाफ नपर्खनुहोस्।",
    ),
}
TOOLS = {
    "visit": (
        "Prepare for a visit",
        "भेटको तयारी",
        [
            ("What would I like to discuss first?", "पहिले केबारे कुरा गर्न चाहन्छु?"),
            ("What would I like explained again?", "के कुरा फेरि बुझ्न चाहन्छु?"),
            ("Which papers should I bring?", "कुन कागजात ल्याउने?"),
            ("What is the next step and who can I ask?", "अब के गर्ने र कसलाई सोध्ने?"),
        ],
    ),
    "family": (
        "Family Health Action Plan",
        "पारिवारिक स्वास्थ्य कार्ययोजना",
        [
            ("Instructions agreed with the care team", "उपचार टोलीसँग तय भएका निर्देशन"),
            ("Task, person responsible and date", "काम, जिम्मेवार व्यक्ति र मिति"),
            ("Next appointment, place and transport", "अर्को भेट, स्थान र यात्रा"),
            (
                "Contact for questions and agreed urgent steps",
                "सोध्ने व्यक्ति र तय गरिएका आकस्मिक कदम",
            ),
            (
                "Can we explain the plan to each other?",
                "हामी एकअर्कालाई योजना बुझाउन सक्छौँ?",
            ),
        ],
    ),
    "discharge": (
        "Leaving hospital",
        "अस्पतालबाट घर फर्कँदा",
        [
            ("Where is my discharge summary?", "मेरो डिस्चार्ज पत्र कहाँ छ?"),
            ("Which instructions changed?", "कुन निर्देशन फेरिए?"),
            ("What should I ask about before going home?", "घर जानुअघि के सोध्ने?"),
            ("When and where is my next review?", "अर्को जाँच कहिले र कहाँ छ?"),
            (
                "Which medicines changed? Who should I call about warning signs?",
                "कुन औषधि फेरिए? चेतावनीका लक्षण देखिए कसलाई सम्पर्क गर्ने?",
            ),
        ],
    ),
    "care": (
        "Caregiver checklist",
        "हेरचाहकर्ताको सूची",
        [
            ("What help does the person want?", "उहाँ कस्तो सहयोग चाहनुहुन्छ?"),
            (
                "Which skill should we practise with staff?",
                "कुन सीप कर्मचारीसँग अभ्यास गर्ने?",
            ),
            (
                "What did the team ask us to record each day?",
                "टोलीले दिनहुँ के लेख्न भनेको छ?",
            ),
            ("Who can share tasks so I can rest?", "मलाई आराम गर्न कसले सघाउन सक्छ?"),
        ],
    ),
    "teach": (
        "Teach-back practice",
        "बुझेको कुरा आफ्नै शब्दमा",
        [
            (
                "What one point will I explain in plain language?",
                "कुन कुरा सरल भाषामा बुझाउने?",
            ),
            ("How will I demonstrate the task?", "काम कसरी देखाउने?"),
            (
                "Ask ‘So I know I explained it clearly, how will you do this at home?’",
                "सोध्नुहोस् ‘मैले स्पष्ट बुझाउन सकेँ कि भनेर जान्न चाहन्छु। घरमा कसरी गर्नुहुन्छ?’",
            ),
            (
                "What needs another explanation or supervised practice?",
                "कुन कुरामा थप व्याख्या वा अभ्यास चाहिन्छ?",
            ),
            ("What next step did we agree on?", "अब के गर्ने सहमति भयो?"),
        ],
    ),
}

# Conversation prompts, not clinical recommendations. Clinical text comes from Edition.
DISCUSSION = {
    "copd": (
        "COPD",
        "सीओपीडी",
        "Breathing and everyday activities",
        "सास फेर्न र दैनिक काम गर्न हुने कठिनाइ",
        "Which changes in my breathing should I tell my care team about?",
        "सास फेर्दा कस्तो परिवर्तन भए उपचार टोलीलाई बताउने?",
    ),
    "hypertension": (
        "Hypertension",
        "उच्च रक्तचाप",
        "Understanding blood pressure readings",
        "रक्तचापको नतिजा बुझ्ने तरिका",
        "What do the two numbers in my blood pressure reading mean for me?",
        "मेरो रक्तचापका दुई अङ्कले के जनाउँछन्?",
    ),
    "type-2-diabetes": (
        "Type 2 diabetes",
        "टाइप २ मधुमेह",
        "Blood sugar and daily routines",
        "रगतमा चिनीको मात्रा र दैनिकी",
        "What should I record about my blood sugar before our next visit?",
        "अर्को भेटअघि रगतमा चिनीको मात्राबारे के टिपेर ल्याऊँ?",
    ),
    "alcohol-related-liver-disease": (
        "Alcohol-related liver disease",
        "मदिरासँग सम्बन्धित कलेजो रोग",
        "Alcohol use and liver health",
        "मदिरा सेवन र कलेजोको स्वास्थ्य",
        "Could you explain my liver test results in plain language?",
        "मेरो कलेजोको जाँचको नतिजा सरल भाषामा बुझाइदिनुहुन्छ?",
    ),
    "alcohol-dependence": (
        "Alcohol dependence syndrome",
        "मदिरा निर्भरता सिन्ड्रोम",
        "Finding support for alcohol use",
        "मदिराको बानीबारे सहयोग खोज्ने तरिका",
        "Who can I speak with privately about my drinking and the support available?",
        "मदिरा सेवन र उपलब्ध सहयोगबारे एकान्तमा कोसँग कुरा गर्न सक्छु?",
    ),
    "chronic-kidney-disease": (
        "Chronic kidney disease",
        "दीर्घ मिर्गौला रोग",
        "Kidney function and follow-up tests",
        "मिर्गौलाको काम र पुनः जाँच",
        "What have my kidney tests shown over time?",
        "पछिल्ला जाँचहरूमा मेरो मिर्गौलाको अवस्था कस्तो देखिएको छ?",
    ),
    "pneumonia": (
        "Pneumonia",
        "निमोनिया",
        "Lung infection and recovery",
        "फोक्सोको सङ्क्रमण र निको हुने समय",
        "What changes should my family look out for while I recover?",
        "म निको हुँदै गर्दा परिवारले के कुरामा ध्यान दिनुपर्छ?",
    ),
}

TASKS = [
    ("BookOpen", "conditions/", "Understand a condition", "रोगबारे बुझ्ने"),
    ("ClipboardList", "tools/visit/", "Prepare for a visit", "जाँचको तयारी गर्ने"),
    ("HeartHandshake", "caregivers/", "Support a family member", "परिवारलाई सघाउने"),
    ("FileText", "library/", "Find a resource", "सामग्री खोज्ने"),
    ("Activity", "videos/", "Watch a video", "भिडियो हेर्ने"),
    ("Printer", "library/#print", "Print a worksheet", "फाराम छाप्ने"),
    ("MapPin", "facilities/", "Find a health facility", "स्वास्थ्य संस्था खोज्ने"),
    ("CircleAlert", "urgent-help/", "Get urgent help", "तुरुन्त सहयोग लिने"),
]

ENQUIRIES = {
    "enquiry": ("General information", "सामान्य जानकारी"),
    "feedback": ("Patient education feedback", "बिरामी शिक्षाबारे सुझाव"),
    "topic": ("Suggest a topic", "विषय सुझाव"),
    "correction": ("Report incorrect information", "गलत जानकारी सच्याउने अनुरोध"),
    "access": ("Accessibility support", "प्रयोग गर्न सहयोग"),
    "professional": ("Professional education", "पेसागत शिक्षा"),
    "collaboration": ("Institutional collaboration", "संस्थागत सहकार्य"),
    "technical": ("Technical problem", "प्राविधिक समस्या"),
}

PAGES.update(
    {
        "mission": (
            "Vision and mission",
            "दृष्टि र उद्देश्य",
            "Health Without Barriers. HCAN works with communities to make health information easier to understand and use. DHEPE aims to help patients and families take part in conversations about their care.",
            "अवरोधरहित स्वास्थ्य। स्वास्थ्य जानकारी बुझ्न र व्यवहारमा उतार्न सजिलो होस् भनेर एचसीएएन समुदायसँग काम गर्छ। बिरामी र परिवारलाई आफ्नै हेरचाहबारे छलफलमा सहभागी गराउनु डीएचईपीईको उद्देश्य हो।",
        ),
        "approach": (
            "Our approach",
            "हाम्रो कार्यविधि",
            "Questions often arise after a visit. A patient and a health worker can write down what they agreed, involve a caregiver with permission and decide what to discuss at follow-up. A printed copy can be useful where internet access is limited.",
            "जाँचपछि पनि प्रश्न उठ्न सक्छन्। बिरामी र स्वास्थ्यकर्मीले सहमति भएका कुरा टिपेर बिरामीको अनुमतिमा हेरचाहकर्तालाई सहभागी गराउन सक्छन्। अर्को भेटमा के सोध्ने भनेर तय गर्नुहोस्। इन्टरनेट सीमित भएको ठाउँमा कागजी प्रति उपयोगी हुन सक्छ।",
        ),
        "methodology": (
            "How to use teach-back",
            "बुझेको कुरा दोहोर्‍याउने अभ्यास",
            "Start with one question in the person’s preferred language. Explain one point and demonstrate a task if appropriate. Invite the person to describe or show it in their own way. If anything is unclear, try another explanation together. Agree on the next step.",
            "व्यक्तिले रोजेको भाषामा एउटा प्रश्नबाट सुरु गर्नुहोस्। एउटा कुरा बुझाउनुहोस् र मिल्छ भने गरेर देखाउनुहोस्। आफूले बुझेको कुरा आफ्नै शब्दमा भन्न वा गरेर देखाउन आग्रह गर्नुहोस्। स्पष्ट नभए अर्को तरिकाले बुझाउनुहोस्। त्यसपछि के गर्ने भनेर सहमति गर्नुहोस्।",
        ),
        "clinical-review": (
            "Clinical review",
            "चिकित्सकीय समीक्षा",
            "An editor submits a draft with sources and a review date. A different clinical reviewer assesses it and records a decision. An authorised programme administrator releases approved editions. English and Nepali editions are reviewed separately.",
            "सम्पादकले स्रोत र समीक्षा मितिसहित मस्यौदा बुझाउँछन्। अर्का चिकित्सकीय समीक्षकले जाँचेर निर्णय लेख्छन्। अधिकारप्राप्त कार्यक्रम प्रशासकले स्वीकृत सामग्री प्रकाशित गर्छन्। नेपाली र अङ्ग्रेजी सामग्रीको छुट्टाछुट्टै समीक्षा हुन्छ।",
        ),
        "editorial-policy": (
            "Editorial policy",
            "सम्पादकीय नीति",
            "Clinical material is versioned. A withdrawn edition or one that has reached its review date is unavailable online. Check the review date on printed copies. Report an error using the topic title, without including personal medical information.",
            "स्वास्थ्य सामग्रीको संस्करण राखिन्छ। फिर्ता लिएको वा समीक्षा मिति पुगेको सामग्री अनलाइन देखिँदैन। छापिएको प्रतिमा समीक्षा मिति हेर्नुहोस्। गल्ती भेटिएमा व्यक्तिगत स्वास्थ्य विवरण नलेखी विषयको शीर्षकसहित जानकारी दिनुहोस्।",
        ),
    }
)
