pipeline {
    agent any

    stages {
        stage('Install Dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            python3 -m venv .venv
                            .venv/bin/python -m pip install -r requirements.txt pytest
                        '''
                    } else {
                        bat '''
                            python -m venv .venv
                            if errorlevel 1 exit /b 1
                            .venv\\Scripts\\python.exe -m pip install -r requirements.txt pytest
                        '''
                    }
                }
            }
        }

        stage('Run Automated Tests') {
            steps {
                script {
                    if (isUnix()) {
                        sh '.venv/bin/python -m pytest tests/test_ci.py -v --junitxml=test-results.xml'
                    } else {
                        bat '.venv\\Scripts\\python.exe -m pytest tests/test_ci.py -v --junitxml=test-results.xml'
                    }
                }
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