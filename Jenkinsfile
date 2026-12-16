pipeline {
    agent any

    environment {
        PYTHON = 'C:\\Users\\Julia\\AppData\\Local\\Programs\\Python\\Python315\\python.exe'
    }

    stages {
        stage('Install Dependencies') {
            steps {
                bat '"%PYTHON%" --version'
                bat '"%PYTHON%" -m venv .venv'
                bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'
                bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt pytest'
            }
        }

        stage('Run Automated Tests') {
            steps {
                bat '.venv\\Scripts\\python.exe -m pytest tests/test_ci.py -v --junitxml=test-results.xml'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
        success {
            echo 'All tests passed.'
        }
        failure {
            echo 'Build failed. Check the console output.'
        }
    }
}