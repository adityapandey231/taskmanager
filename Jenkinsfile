pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Build') {
            steps {
                sh 'python3 -m venv venv'
                sh '. venv/bin/activate && pip install -r requirements.txt'
            }
        }
        stage('Test') {
            steps {
                sh '. venv/bin/activate && pytest'
            }
        }
        stage('Secure Credentials') {
            steps {
                withCredentials([string(credentialsId: 'flask-secret-key', variable: 'SECRET_KEY')]) {
                    sh 'echo "Secret from Jenkins credentials: $SECRET_KEY"'
                }
            }
        }
        stage('Package') {
            steps {
                sh 'docker build -t taskmanager:${BUILD_NUMBER} .'
            }
        }
    }
}