IMPORTANT: Certain python libraries are required to run this so install all packages by running in your virtual environment
`pip install -r requirements.txt`

create .env file in CA1_Dataset_Instructions and write

LTA_API_KEY=`INSERT API KEY HERE`

api key is found from [LTA Datamall](https://datamall.lta.gov.sg/content/datamall/en/request-for-api.html)

How to run:
INSTALL DOCKER FIRST AS THIS REQUIRES DOCKER

In terminal under the .../CA1 directory, run `docker compose up -d` and verify cluster is up by accessing the [hdfs webui](https://127.0.0.1:9870) and [hdfs webui](https://127.0.0.1:8088)

Attach to client container to query the hdfs!

NOTEBOOKS directory contains data analytical mapreduce tasks to run on the data

EVIDENCE was used for the project but can be used here as a reference point
