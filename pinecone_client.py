from pinecone import Pinecone

pc = Pinecone(api_key="pcsk_5QySiC_JxFeBAE4Q9dnX2HNP8kPDpbsGDnXhhY4K8KDnBGC97rsRguLC7eQSN5JXEFTuWh")
index = pc.Index("transport-enquiry")

# Ensure we use the index's configured dimension when building vectors for upsert.
stats = index.describe_index_stats()
dimension = stats.get("dimension")
print(stats)

if not dimension:
    raise RuntimeError("Unable to determine index dimension from describe_index_stats().")

def make_vector(value: float, dim: int) -> list[float]:
    """Create a vector of length `dim` filled with `value`.

    This is a placeholder; in production you should generate real embeddings.
    """
    return [value] * dim

# English namespace
english_data = [
    {"id": "bus_chennai", "values": make_vector(0.1, dimension), "metadata": {"text": "Next bus to Chennai is at 08:00 from platform 1."}},
    {"id": "bus_madurai", "values": make_vector(0.2, dimension), "metadata": {"text": "Next bus to Madurai is at 09:30 from platform 2."}},
    {"id": "bus_salem", "values": make_vector(0.3, dimension), "metadata": {"text": "Next bus to Salem is at 11:00 from platform 3."}},
    {"id": "bus_karur", "values": make_vector(0.4, dimension), "metadata": {"text": "Next bus to Karur is at 12:15 from platform 4."}},
    {"id": "bus_namakkal", "values": make_vector(0.5, dimension), "metadata": {"text": "Next bus to Namakkal is at 13:00 from platform 5."}},
    {"id": "bus_thanjavur", "values": make_vector(0.6, dimension), "metadata": {"text": "Next bus to Thanjavur is at 14:30 from platform 6."}},
    {"id": "bus_trichy", "values": make_vector(0.7, dimension), "metadata": {"text": "Next bus to Trichy is at 15:45 from platform 7."}}
]

index.upsert(vectors=english_data, namespace="english")


# Tamil namespace
tamil_data = [
    {"id": "bus_chennai", "values": make_vector(0.1, dimension), "metadata": {"text": "சென்னைக்கு அடுத்த பேருந்து காலை 08:00 மணிக்கு பிளாட்பார்ம் 1ல் உள்ளது."}},
    {"id": "bus_madurai", "values": make_vector(0.2, dimension), "metadata": {"text": "மதுரைக்கு அடுத்த பேருந்து காலை 09:30 மணிக்கு பிளாட்பார்ம் 2ல் உள்ளது."}},
    {"id": "bus_salem", "values": make_vector(0.3, dimension), "metadata": {"text": "சேலத்திற்கு அடுத்த பேருந்து காலை 11:00 மணிக்கு பிளாட்பார்ம் 3ல் உள்ளது."}},
    {"id": "bus_karur", "values": make_vector(0.4, dimension), "metadata": {"text": "கரூருக்கு அடுத்த பேருந்து மதியம் 12:15 மணிக்கு பிளாட்பார்ம் 4ல் உள்ளது."}},
    {"id": "bus_namakkal", "values": make_vector(0.5, dimension), "metadata": {"text": "நாமக்கலுக்கு அடுத்த பேருந்து மதியம் 01:00 மணிக்கு பிளாட்பார்ம் 5ல் உள்ளது."}},
    {"id": "bus_thanjavur", "values": make_vector(0.6, dimension), "metadata": {"text": "தஞ்சாவூருக்கு அடுத்த பேருந்து மதியம் 02:30 மணிக்கு பிளாட்பார்ம் 6ல் உள்ளது."}},
    {"id": "bus_trichy", "values": make_vector(0.7, dimension), "metadata": {"text": "திருச்சிக்கு அடுத்த பேருந்து மதியம் 03:45 மணிக்கு பிளாட்பார்ம் 7ல் உள்ளது."}}
]

index.upsert(vectors=tamil_data, namespace="tamil")


# Hindi namespace
hindi_data = [
    {"id": "bus_chennai", "values": make_vector(0.1, dimension), "metadata": {"text": "चेन्नई के लिए अगली बस सुबह 08:00 बजे प्लेटफॉर्म 1 से है।"}},
    {"id": "bus_madurai", "values": make_vector(0.2, dimension), "metadata": {"text": "मदुरै के लिए अगली बस सुबह 09:30 बजे प्लेटफॉर्म 2 से है।"}},
    {"id": "bus_salem", "values": make_vector(0.3, dimension), "metadata": {"text": "सेलम के लिए अगली बस सुबह 11:00 बजे प्लेटफॉर्म 3 से है।"}},
    {"id": "bus_karur", "values": make_vector(0.4, dimension), "metadata": {"text": "करूर के लिए अगली बस दोपहर 12:15 बजे प्लेटफॉर्म 4 से है।"}},
    {"id": "bus_namakkal", "values": make_vector(0.5, dimension), "metadata": {"text": "नमक्कल के लिए अगली बस दोपहर 01:00 बजे प्लेटफॉर्म 5 से है।"}},
    {"id": "bus_thanjavur", "values": make_vector(0.6, dimension), "metadata": {"text": "तंजावुर के लिए अगली बस दोपहर 02:30 बजे प्लेटफॉर्म 6 से है।"}},
    {"id": "bus_trichy", "values": make_vector(0.7, dimension), "metadata": {"text": "त्रिची के लिए अगली बस दोपहर 03:45 बजे प्लेटफॉर्म 7 से है।"}}
]

index.upsert(vectors=hindi_data, namespace="hindi")

print("Data uploaded with separate namespaces")