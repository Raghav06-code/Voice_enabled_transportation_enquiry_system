from pinecone import Pinecone
pc = Pinecone(api_key="pcsk_5QySiC_JxFeBAE4Q9dnX2HNP8kPDpbsGDnXhhY4K8KDnBGC97rsRguLC7eQSN5JXEFTuWh")
index = pc.Index("transport-enquiry")
print(index.describe_index_stats())