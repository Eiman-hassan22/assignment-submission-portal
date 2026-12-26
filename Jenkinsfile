```groovy
pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Verify Docker') {
            steps {
                sh 'docker --version'
                sh 'docker buildx version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'mkdir -p test-results'
                sh 'docker compose build portal test'
                sh 'docker tag assignment-portal:compose assignment-portal:build-${BUILD_NUMBER}'
            }
        }

        stage('Test in Docker Container') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE/test-results:/reports" \
                    -e DATA_DIR=/tmp/test-data \
                    assignment-portal:build-${BUILD_NUMBER} \
                    python -m pytest -v --junitxml=/reports/docker-results.xml
                '''
            }
        }

        stage('Test with Docker Compose') {
            steps {
                sh 'docker compose run --rm test'
            }
        }

        stage('Deploy') {
            steps {
                sh 'docker compose up -d --no-deps portal'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results/*.xml'
        }
    }
}
```