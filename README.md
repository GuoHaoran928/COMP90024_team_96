# Cloud-Native Australian Social Media Insights for Politics

**Team 96 – COMP90024 Assignment 2**

**Team Members - Student ID：**

- Dongqiao He : 1373829
- Muhan Chu : 1346862
- Haoran Guo : 1346476
- Hao Tian : 1342982
- Qiurong Li : 1383954

# Overview

This project deployed a cloud-native pipeline on the Melbourne Research Cloud (MRC) to analyze speech on Australian social networking sites, primarily based on hashtag/#auspol. The backend leverages Kubernetes, Fission and Elasticsearch, and the frontend runs in Jupyter Notebooks for interactive visualization

# System Architecture

The architecture follows a modular pipeline:

- **backend/ :**
    - aussocialdata/ : (corresponding deployment files in Fission)
        - [aussocialdata.py](http://aussocialdata.py) : Collects public au_social web posts, performs sentiment analysis, and uploads the results to Elasticsearch in bulk.
        - requirements.txt: the python library version required for aussocialdata.py in fission.
    - library/ :
        - Commons.py: Provides shared configuration utilities for loading environment variables and constructing Elasticsearch authentication and endpoint URLs
        - SocailPostDocument.py: Defines methods to insert, update, and search social media post documents in Elasticsearch using the configuration provided by Commons.py
    - mastodondata/: (corresponding deployment files in Fission)
        - [mastodondata.py](http://mastodondata.py) : Collects public Mastodon posts, performs sentiment analysis, and uploads the results to Elasticsearch in bulk.
        - build.sh: Installs dependencies and copies the source package to the deployment directory before deployment.
        - requirements.txt: the python library version required for [mastodondata.py](http://mastodondata.py) in fission.
- **database/** ：
    - aussocialdata index.py: Defines the Elasticsearch index mapping for storing posts collected from Aus.Social, including fields like sentiment, tags, and timestamps
    - mastodondata index.md: Describes the index structure for Mastodon post data, capturing metadata such as user info, text content, and sentiment analysis results
    - state-store index.md: Specifies the index configuration for tracking the latest collected post ID to support incremental data collection from Mastodon
- **docs/ : contains the final report (pdf version).**
- **test/ :**
    - elasticsearch_test/:
        - insert_test.py: Tests the insertion of a sample social post document into Elasticsearch using the SocailPostDocument interface
        - search_test.py: Tests keyword-based search functionality in Elasticsearch to retrieve social post documents
    - configmap_test: Loads and parses configuration values for Elasticsearch from mounted ConfigMap files
    - python39XEnv_test.py: Simple environment test script returning a static response to verify Fission Python 3.9 runtime
- **frontend/ :**
    - extract_all_tags/ : (corresponding deployment files in Fission)
        - extract_all_tag.py: query and preprocess the amount of all tags by time (year, month, etc.) built in Fission from Elasticsearch data.
        - [build.sh](http://build.sh/): Installs dependencies and copies the source package to the deployment  directory before deployment.
        - requirements.txt: the python library version required for extract_all_tag.py in Fission.
    - extract_auspol/ : (corresponding deployment files in Fission)
        - extract_auspol_data.py: query and preprocess the amount of Australia politics tags by time (year, month, etc.) built in Fission from Elasticsearch data.
        - [build.sh](http://build.sh/): Installs dependencies and copies the source package to the deployment  directory before deployment.
        - requirements.txt: the python library version required for extract_auspol_data.py in Fission.
    - All_tag_analysis.ipynb: The visualization about all tags post in Mastodon and Au social.
    - auspol_plot_function.py: Encapsulate the visualization function used in auspol_tag_analysis.ipynb
    - auspol_tag_analysis.ipynb: The visualization about Australia politics tags post in Mastodon and Au social.
    - command: contains the command for Frontend to End detailed Fission deployment.
    - extract_all_tags.md: Deploys extract_all_tag.py to Fission by zipping the source, creating a package, and registering the function with a Python 3.9 environment.

# Project Deployment and Running Guide

This project relies on **Elasticsearch (ES)**, **Kubernetes (K8s)**, and **Fission**. Below are the deployment and running steps starting from the workshop environment.

## 1. Environment Setup

### 1.1 Install Docker

Ensure Docker is installed and running:

```bash
# Check Docker version
docker --version
```

### 1.2 Install kubectl

```bash
# Download kubectl
curl -LO "<https://dl.k8s.io/release/$>(curl -L -s <https://dl.k8s.io/release/stable.txt>)/bin/darwin/amd64/kubectl"
# Grant execution permission
chmod +x kubectl
# Move to PATH directory
sudo mv kubectl /usr/local/bin/
# Verify installation
kubectl version --client
```

### 1.3 Install Fission CLI

```bash
# Download Fission CLI
curl -Lo fission <https://github.com/fission/fission/releases/download/v1.20.0/fission-v1.20.0-darwin-amd64>
# Grant execution permission
chmod +x fission
# Move to PATH directory
sudo mv fission /usr/local/bin/
# Verify installation
fission --version

```

---

## 2. Start Kubernetes Cluster

Use minikube to start a local K8s cluster:

```bash
minikube start
```

## 3. Deploy Elasticsearch to K8s

### 3.1 Create Elasticsearch Deployment and Service

```bash
kubectl apply -f k8s/elasticsearch-deployment.yaml
kubectl apply -f k8s/elasticsearch-service.yaml
```

> Note: Ensure k8s/elasticsearch-deployment.yaml and k8s/elasticsearch-service.yaml are prepared with the necessary ES deployment and service configurations.
> 

### 3.2 Check Elasticsearch Status

```bash
kubectl get pods
kubectl get svc
```

Confirm that the ES pod is running and the service is exposed.

### 3.3 Create Elasticsearch Indices

Create the `mastodondata` index:

```bash
curl -XPUT -k '<https://127.0.0.1:9200/mastodondata>' \\
  -H 'Content-Type: application/json' \\
  -d '{
    "settings": {
      "number_of_shards": 3,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "timestamp":          { "type": "date" },
        "source":             { "type": "keyword" },
        "id":                 { "type": "keyword" },
        "created_at":         { "type": "date" },
        "account_id":         { "type": "keyword" },
        "account_username":   { "type": "keyword" },
        "text":               { "type": "text" },
        "note":               { "type": "keyword" },
        "tags":               { "type": "keyword" },
        "sentiment":          { "type": "float" },
        "subjectivity":       { "type": "float" }
      }
    }
  }' \\
  --user 'elastic:elastic' | jq '.'
```

Create the `aussocialdata` index:

```bash
curl -XPUT -k '<https://127.0.0.1:9200/aussocialdata>' \\
  -H 'Content-Type: application/json' \\
  -d '{
    "settings": {
      "number_of_shards": 3,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "timestamp":          { "type": "date" },
        "source":             { "type": "keyword" },
        "id":                 { "type": "keyword" },
        "created_at":         { "type": "date" },
        "account_id":         { "type": "keyword" },
        "account_username":   { "type": "keyword" },
        "text":               { "type": "text" },
        "note":               { "type": "keyword" },
        "tags":               { "type": "keyword" },
        "sentiment":          { "type": "float" },
        "subjectivity":       { "type": "float" }
      }
    }
  }' \\
  --user 'elastic:elastic' | jq '.'
```

## 4. Install and Configure Fission

### 4.1 Install Fission

```bash
kubectl create namespace fission
kubectl create -k "github.com/fission/fission/crds/v1?ref=v1.20.0"
kubectl create -k "github.com/fission/fission/specs/namespace?ref=v1.20.0"
```

### 4.2 Deploy Fission Service

```bash
kubectl apply -k "github.com/fission/fission/specs/namespace?ref=v1.20.0"
```

### 4.3 Verify Fission Installation

```bash
kubectl get pods -n fission
```

## 5. Deploy Fission Function

### 5.1 Create Environment

For example, using Python:

```bash
fission environment create --name pyenv --image fission/python-env
```

### 5.2 Deploy Function

```bash
fission function create --name myfunc --env pyenv --code myfunc.py
```

### 5.3 Create Route

```bash
fission route create --function myfunc --url /myfunc --method GET
```

## 6. Access Services

### 6.1 Port Forwarding (if needed for local access)

```bash
kubectl port-forward svc/elasticsearch 9200:9200
kubectl port-forward svc/fission-router 8888:80 -n fission
```

### 6.2 Access Fission Function

```bash
curl <http://localhost:8888/myfunc>
```

## 7. Other Common Commands

- Check all pod statuses:
    
    ```bash
    kubectl get pods -A
    ```
    
- List Fission functions:
    
    ```bash
    fission function list
    ```
    

## 8. Clean Up Resources

```bash
kubectl delete -f k8s/elasticsearch-deployment.yaml
kubectl delete -f k8s/elasticsearch-service.yaml
fission function delete --name myfunc
fission environment delete --name pyenv
```

## 9. Testing environment isolation

Testing K8s ConfigMap-based configuration

Testing direct connection to Elasticsearch and query results

### 9.1 Test Environment Function

Command:

```bash
fission fn test --name testenvfn
```

Expected Output:

```bash
{"message":"OK"}
```

This confirms that the test function environment is working properly and the runtime is correctly initialized

### 9.2 Test ConfigMap-Based Configuration Retrieval

Command:

```bash
fission fn test --name elastic-fn
```

Expected Output:

```bash
{
  "databases": ["mastodondata"],
  "password": "elastic",
  "url": "https://elasticsearch-master.elastic.svc.cluster.local:9200",
  "username": "elastic"
}
```

This verifies that:
The function correctly reads Elasticsearch connection details from Kubernetes ConfigMap.
The handler() method successfully parses and returns the necessary fields for further use

### 9.3 Test Elasticsearch Data Query (Python Script)

Run the following from the project root:

```bash
cd ~/COMP90024_team_96
export PYTHONPATH=$(pwd)
python test/elasticsearch_test/search_test.py
```

Expected Output (truncated):

```bash
{
  "took": 38,
  "timed_out": false,
  "_shards": {
    "total": 3,
    "successful": 3,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 10000,
      "relation": "gte"
    },
    "hits": [
      {
        "_index": "mastodondata",
        "_source": {
          "timestamp": "2025-05-06T06:57:57.180653",
          "source": "https://mastodon.au",
          "account_username": "SaraIsSkyBlue",
          "text": "<p>I&#39;m curious whether Auckland, should they make the GF...</p>",
        }，
        ...
      }
    ]
  }
}
Status code: 200
```

## 9. Notes

- Adjust the commands based on your actual project code, function names, and environment names.
- If there are additional dependencies or initialization scripts, please add them at the end of this README.'

For more detailed configuration file examples or if you encounter specific issues, please provide additional details.

# Running the Frontend

### 5.1 Port Forwarding

```
kubectl port-forward svc/router 8999:80 -n fission
```

### 5.2 Jupyter Notebook

```
jupyter notebook frontend/all_tag_analysis.ipynb
```

This sends POST requests to:

- `http://localhost:8999/api/extract-tags`
- `http://localhost:8999/api/extract-auspol`

# Trouble shooting

- **Fission timeout:**
    
    To address Fission timeout issues, we optimized the query logic instead of increasing the timeout threshold (--timeout). We replaced `scan()` with a targeted tag match and limited returned fields to reduce payload size. This improved Elasticsearch performance and ensured execution within the 60-second limit. We also batched Mastodon API requests (max 1,000 records) to avoid server overload.
    
- **Python module not found:**
    
    Ensure all dependencies are listed in `requirements.txt` and loaded when the Fission environment is created.
    
- **Elasticsearch rejects document:**
    
    Some fields such as `tags` are nested lists. These must be flattened before inserting into ES or you must define proper mappings.
    

## Future Improvements

- Introduce Redis as a message queue for async ingestion
- Extend to more social media platforms
- Add semantic clustering and topic tracking