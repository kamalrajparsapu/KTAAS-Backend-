from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities.engine import OperatorConfig
from faker import Faker
fake = Faker()

pii_analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

fake_operators = {
    "PERSON": OperatorConfig("custom", {"lambda": lambda x: fake.name()}),
    "PHONE_NUMBER": OperatorConfig("custom", {"lambda": lambda x: fake.phone_number()}),
    "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": lambda x: fake.email()}),
    "LOCATION": OperatorConfig("custom", {"lambda": lambda x: fake.state()}),
    "CREDIT_CARD": OperatorConfig("custom", {"lambda": lambda x: fake.credit_card_number()}),
    "IP_ADDRESS": OperatorConfig("custom", {"lambda": lambda x: fake.ipv4_private()}),
    "MEDICAL_LICENSE": OperatorConfig("custom", {"lambda": lambda x: fake.random_number()}),
    "US_SSN": OperatorConfig("custom", {"lambda": lambda x: fake.ssn()}),
    "US_PASSPORT": OperatorConfig("custom", {"lambda": lambda x: fake.passport_number()}),
    "US_BANK_NUMBER": OperatorConfig("replace", {"new_value": "800-285-8585"}),
    "US_DRIVER_LICENSE": OperatorConfig("replace", {"new_value": "G544063719250"}),
    "DEFAULT": OperatorConfig(operator_name="mask", 
                              params={'chars_to_mask': 10, 
                                      'masking_char': '*',
                                      'from_end': False}),
}

def pii_anonymize(input_text):
    try :
        info_types = ["PHONE_NUMBER", "PERSON", "EMAIL_ADDRESS", "LOCATION", "CREDIT_CARD", "IP_ADDRESS", "MEDICAL_LICENSE", "US_SSN", "US_PASSPORT", "US_BANK_NUMBER", "US_DRIVER_LICENSE"]

        pii_results = pii_analyzer.analyze(
            text=input_text, entities=info_types, language="en"
        )
        # Analyzer results are passed to the AnonymizerEngine for anonymization
        anonymized_dict = anonymizer.anonymize(
            text=input_text, analyzer_results=pii_results, operators=fake_operators 
        )

        return anonymized_dict.text
    except Exception as e:
        # print(f"Error processing text: {input_text}\nException: {e}")
        return input_text
