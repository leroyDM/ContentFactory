"""
Module:
    Script Writer

Purpose:
    Convert structured historical research into a documentary script.
"""

from datetime import datetime


class ScriptWriter:

    def __init__(self):

        self.language = "Hindi"

        self.subtitle_language = "English"

    def generate(self, research):

        title = research["title"]

        timeline = research["timeline"]

        introduction = f"""
इतिहास केवल तिथियों और युद्धों का संग्रह नहीं है।

यह उन लोगों की कहानी है जिन्होंने पूरी सभ्यता की दिशा बदल दी।

आज की इस डॉक्यूमेंट्री में हम जानेंगे —

{title}

"""

        body = f"""
समय अवधि

{timeline}

यह कहानी केवल एक व्यक्ति की नहीं,

बल्कि उस पूरे दौर की है जिसने भारत के इतिहास को हमेशा के लिए बदल दिया।

आगे के भागों में हम क्रमबद्ध तरीके से

राजनीति,
साम्राज्य,
युद्ध,
रणनीति,
और उन व्यक्तियों को समझेंगे

जिन्होंने इस इतिहास को आकार दिया।
"""

        ending = """

लेकिन...

यह तो केवल शुरुआत है।

अगले भाग में हम उस राजनीतिक परिस्थिति को समझेंगे

जिसने इस पूरे इतिहास की नींव रखी।

"""

        return {

            "title": title,

            "language": self.language,

            "subtitle_language": self.subtitle_language,

            "generated_on": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "script": introduction + body + ending

        }