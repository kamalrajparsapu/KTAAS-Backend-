from genaicore import toxicity_classifier


def toxic_detection(input_text: str):
    result = toxicity_classifier(input_text[:500])
    return result