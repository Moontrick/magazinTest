pipeline {
    agent any

    triggers {
        cron('0 8 * * *')
    }

    environment {
        PYTHONPATH = '.'
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/Moontrick/magazinTest.git'
            }
        }

        stage('Install dependencies') {
            steps {
                bat '''
                    python -m venv venv
                    call venv\\Scripts\\activate
                    pip install -r requirements.txt
                    playwright install chromium
                '''
            }
        }

        stage('Run tests') {
            steps {
                bat '''
                    call venv\\Scripts\\activate
                    pytest -c pytest-ci.ini --alluredir=allure-results
                '''
            }
        }

        stage('Allure report') {
            steps {
                allure([
                    reportBuildPolicy: 'ALWAYS',
                    results: [[path: 'allure-results']]
                ])
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'logs\\**\\*', allowEmptyArchive: true
        }
        failure {
            echo 'Тесты упали — проверь Allure отчёт'
        }
    }
}