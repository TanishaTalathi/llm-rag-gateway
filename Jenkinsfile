// Declarative Jenkins pipeline for the RAG gateway.
//
// Flow: checkout -> run unit tests -> build the Docker image ->
// enforce a quality gate on groundedness scores -> deploy to Kubernetes.
// Each stage echoes what it's doing so pipeline logs are easy to follow.
pipeline {
    agent any

    environment {
        // Where the quality gate reads live groundedness metrics from.
        // Override in Jenkins job config if the app isn't on localhost:8000.
        METRICS_URL = "http://localhost:8000/metrics"
    }

    stages {
        stage('Checkout') {
    steps {
        echo 'Using pasted pipeline script (no SCM checkout needed)'
    }
}

        stage('Test') {
            steps {
                echo 'Running pytest test suite...'
                sh 'pip install -r requirements.txt'
                sh 'pytest tests/ -v'
            }
        }

        stage('Build image') {
            steps {
                echo 'Building Docker image rag-gateway:latest...'
                sh 'docker build -t rag-gateway:latest .'
            }
        }

        stage('Quality gate') {
            steps {
                echo 'Checking average groundedness score against threshold...'
                sh 'python scripts/quality_gate.py'
            }
        }

        stage('Deploy') {
            steps {
                echo 'Applying Kubernetes manifests from k8s/...'
                sh 'kubectl apply -f k8s/'
            }
        }
    }

    post {
        success {
            echo 'Pipeline succeeded: tests passed, quality gate passed, and the app was deployed.'
        }
        failure {
            echo 'Pipeline failed: check the stage logs above to see whether tests, the quality gate, or the deploy step failed.'
        }
    }
}
