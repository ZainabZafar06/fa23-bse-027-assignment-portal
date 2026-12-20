// CSC418 Assignment 3 - Zainab Zafar (FA23-BSE-027)
pipeline {
    agent { label 'fa23-bse-027-linux' }

    options {
        skipDefaultCheckout(true)
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 15, unit: 'MINUTES')
    }

    // Check GitHub for new commits every minute.
    triggers { pollSCM('* * * * *') }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                script { env.GIT_COMMIT = checkout(scm).GIT_COMMIT }
                sh 'rm -rf reports && mkdir reports && git log -1 --oneline'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    {
                        echo "Job name     : $JOB_NAME"
                        echo "Build number : $BUILD_NUMBER"
                        echo "Agent name   : $NODE_NAME"
                        echo "Hostname     : $(hostname)"
                        echo "Workspace    : $WORKSPACE"
                        echo "Commit       : $GIT_COMMIT"
                        python3 --version
                    } | tee reports/environment.txt
                '''
            }
        }

        // catchError marks the build FAILED but lets the later stages run,
        // so a report is generated, archived and sent for failed builds too.
        stage('Install Dependencies') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        python3 -m venv .venv
                        .venv/bin/pip install --disable-pip-version-check -r requirements.txt
                    '''
                }
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        .venv/bin/python -m pytest -v \
                            --junitxml=reports/junit.xml \
                            --json-report --json-report-file=reports/pytest-report.json
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh 'python3 scripts/build_report.py && cat reports/test-report.json'
            }
        }

        stage('Archive Artifacts') {
            steps {
                junit testResults: 'reports/junit.xml', allowEmptyResults: true
                archiveArtifacts artifacts: 'reports/*', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'python3 scripts/send_report.py --url "$RECEIVER_URL"'
            }
        }
    }
}
