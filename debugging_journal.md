# client container crashing
My client container consistently crashed when performing mapreduce tasks. I fixed it by increasing the memory limit of the client container as the operations of the mapreduce task is performed in the ram.

# carpark dataset not downloading properly
the datagov_download.py file only retried the download when received error code 429. This is because of a undersight in the get_json function to read the api response. I fixed this by accounting for 5xx error codes as well (server errors).