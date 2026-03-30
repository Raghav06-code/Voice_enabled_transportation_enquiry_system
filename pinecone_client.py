from pinecone import Pinecone

pc = Pinecone(api_key="pcsk_5QySiC_JxFeBAE4Q9dnX2HNP8kPDpbsGDnXhhY4K8KDnBGC97rsRguLC7eQSN5JXEFTuWh")
index = pc.Index("transport-enquiry")

stats = index.describe_index_stats()
dimension = stats.get("dimension")
print(stats)

if not dimension:
    raise RuntimeError("Unable to determine index dimension from describe_index_stats().")

def make_vector(value: float, dim: int) -> list[float]:
    """Create a vector to mock real embeddings."""
    idx = int(round(value * 10))
    vec = [0.0] * dim
    if idx < dim:
        vec[idx] = 1.0
    else:
        vec[0] = 1.0
    return vec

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

conv_data = [
    {"id": "who_are_you", "values": make_vector(0.9, dimension), "metadata": {"text": "I am your Voice-Based Transport Enquiry System. I can help you find routes, check vehicle details, and lookup station info."}},
    {"id": "whatsapp_help", "values": make_vector(0.8, dimension), "metadata": {"text": "While I am a voice assistant for transport, I can help you find bus and train timings just like a helpful WhatsApp bot!"}}
]
index.upsert(vectors=conv_data, namespace="english")

def query_pinecone(text, namespace="en"):
    ns_map = {"en": "english", "ta": "tamil", "hi": "hindi"}
    target_ns = ns_map.get(namespace, "english")
    
    text_lower = text.lower()
    if "chennai" in text_lower:
        vec = make_vector(0.1, dimension)
    elif "madurai" in text_lower:
        vec = make_vector(0.2, dimension)
    elif "salem" in text_lower:
        vec = make_vector(0.3, dimension)
    elif "karur" in text_lower:
        vec = make_vector(0.4, dimension)
    elif "namakkal" in text_lower:
        vec = make_vector(0.5, dimension)
    elif "thanjavur" in text_lower:
        vec = make_vector(0.6, dimension)
    elif "trichy" in text_lower:
        vec = make_vector(0.7, dimension)
    elif "who" in text_lower or "what" in text_lower or "assistant" in text_lower:
        vec = make_vector(0.9, dimension)
    elif "whatsapp" in text_lower:
        vec = make_vector(0.8, dimension)
    else:
        return None
        
    results = index.query(vector=vec, top_k=1, include_metadata=True, namespace=target_ns)
    if results and results.get("matches"):
        return results["matches"][0]["metadata"]["text"]
    return None

print("Data uploaded with separate namespaces and query function ready.")
