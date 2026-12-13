from django.db import migrations

rows = [
    (
        "patient-navigation",
        (
            "Patient Navigation and Service Connection Programme",
            "Find the right service and prepare for your visit.",
            "Patients and families arranging care",
            "A navigator would check service details with a facility and help families list documents, questions and travel arrangements.",
            "Ask HCAN about testing the directory or contributing verified service details.",
        ),
        (
            "बिरामी मार्गदर्शन तथा सेवा सम्पर्क कार्यक्रम",
            "उपयुक्त सेवा खोज्न र भेटको तयारी गर्न सहयोग।",
            "सेवा खोज्ने बिरामी तथा परिवार",
            "सहयोगीले संस्थासँग सेवा पुष्टि गरी कागजात, प्रश्न र यात्राको सूची बनाउन मद्दत गर्नेछन्।",
            "सेवा विवरण दिन वा सूची परीक्षण गर्न एचसीएएनलाई सम्पर्क गर्नुहोस्।",
        ),
    ),
    (
        "after-discharge",
        (
            "After-Discharge Follow-up and Patient Support Programme",
            "Help families understand the written plan before going home.",
            "People leaving hospital and their chosen caregivers",
            "Staff would review the discharge sheet with families, invite them to explain it back and agree on a follow-up contact with consent.",
            "Hospitals can enquire about testing the discharge worksheet.",
        ),
        (
            "डिस्चार्जपछिको पुनः जाँच तथा बिरामी सहयोग कार्यक्रम",
            "घर जानुअघि लिखित योजना बुझ्न सहयोग।",
            "अस्पतालबाट घर फर्कने बिरामी र हेरचाहकर्ता",
            "टोलीले डिस्चार्ज पत्र सँगै हेर्ने, बुझेको कुरा भन्न लगाउने र सहमतिमा पुनः सम्पर्क तय गर्नेछ।",
            "अस्पतालले डिस्चार्ज फाराम परीक्षणबारे सोध्न सक्छन्।",
        ),
    ),
    (
        "community-days",
        (
            "Community Health Support Days",
            "Make health education easier to reach close to home.",
            "Community members and local health workers",
            "Local hosts would arrange small group discussions, practical demonstrations and supervised practice. Confirmed dates will appear here.",
            "Enquire about hosting an accessible local session.",
        ),
        (
            "सामुदायिक स्वास्थ्य सहयोग दिवस",
            "घरनजिक स्वास्थ्य शिक्षा उपलब्ध गराउने।",
            "स्थानीय बासिन्दा र स्वास्थ्यकर्मी",
            "समूह छलफल, प्रदर्शन तथा सुपरिवेक्षणमा अभ्यास गर्ने योजना छ। निश्चित मिति यहाँ राखिनेछ।",
            "स्थानीय कार्यक्रम आयोजना गर्न सम्पर्क गर्नुहोस्।",
        ),
    ),
    (
        "patient-experience",
        (
            "Patient Experience and Suggestion Network",
            "Learn which parts of health education are hard to use.",
            "Patients and caregivers",
            "The team would group suggestions by topic, revise materials and report changes back to participants.",
            "Use feedback to tell us which words or formats need improvement. Leave out personal health details.",
        ),
        (
            "बिरामी अनुभव तथा सुझाव सञ्जाल",
            "स्वास्थ्य शिक्षा प्रयोगमा हुने कठिनाइ बुझ्ने।",
            "बिरामी र हेरचाहकर्ता",
            "टोलीले सुझाव वर्गीकरण गरी सामग्री सुधार्ने र सहभागीलाई जानकारी दिने योजना छ।",
            "स्वास्थ्य विवरण नराखी कठिन शब्द वा ढाँचाबारे सुझाव दिनुहोस्।",
        ),
    ),
    (
        "family-health-action-plan",
        (
            "Family Health Action Plan",
            "Keep the instructions agreed with your care team in one place.",
            "Patients and family members they choose",
            "Print the worksheet. Write down agreed tasks, who will help and the next appointment. Ask your team to check any unclear points.",
            "Use the blank plan privately. Please do not send us your completed sheet.",
        ),
        (
            "पारिवारिक स्वास्थ्य कार्ययोजना",
            "उपचार टोलीसँग तय भएका कुरा एकै ठाउँमा राख्ने।",
            "बिरामी र उहाँले छान्नुभएका परिवारका सदस्य",
            "फाराम छाप्नुहोस्। तय भएका काम, सहयोगी र अर्को भेट लेख्नुहोस्। अन्योल भए टोलीसँग सोध्नुहोस्।",
            "भरिएको फाराम आफैँसँग राख्नुहोस्। हामीलाई नपठाउनुहोस्।",
        ),
    ),
]


def seed(apps, schema_editor):
    for slug, en, ne in rows:
        for lang, data in [("en", en), ("ne", ne)]:
            apps.get_model("hub", "Programme").objects.create(
                slug=slug,
                language=lang,
                **dict(
                    zip(
                        [
                            "title",
                            "objective",
                            "beneficiaries",
                            "activities",
                            "participation",
                        ],
                        data,
                    )
                ),
            )


class Migration(migrations.Migration):
    dependencies = [("hub", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
