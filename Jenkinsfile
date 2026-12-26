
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
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'docker compose build portal test'
            }
        }

        stage('Test') {
            steps {
                sh 'docker compose run --rm test'
                junit 'test-results/compose-results.xml'
            }
        }

        stage('Deploy') {
            steps {
                sh 'docker compose up -d --build portal'
            }
        }
    }
}
