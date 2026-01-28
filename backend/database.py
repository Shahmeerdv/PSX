from pymongo import MongoClient

# REPLACE WITH YOUR CONNECTION STRING
MONGO_URI = "mongodb://shahmeer:shahmeer123@ac-u5z4vcm-shard-00-00.aoj01ow.mongodb.net:27017,ac-u5z4vcm-shard-00-01.aoj01ow.mongodb.net:27017,ac-u5z4vcm-shard-00-02.aoj01ow.mongodb.net:27017/finwise_db?ssl=true&authSource=admin"

client = MongoClient(MONGO_URI)
db = client.finwise_db

# Easy access export
users_collection = db["users"]