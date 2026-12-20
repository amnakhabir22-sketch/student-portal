pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        IMAGE = "amnakh12/student-portal:jenkins-${BUILD_NUMBER}"
        AZURE_TENANT_ID = "0ead2f90-6112-4fbc-8ff7-272f1d8aa897"
        AZURE_SUBSCRIPTION_ID = "feca2a42-edf8-4c75-9a18-d4050fe78bd1"
        APP_URL = "https://student-portal-amna-fzc6cxbzhpgmgcg2.westus3-01.azurewebsites.net"
    }

    stages {
        stage('Source Code Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Dependency Installation') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Build') {
            steps {
                sh '.venv/bin/python -m py_compile app.py test_app.py'
            }
        }

        stage('Testing') {
            steps {
                sh '.venv/bin/python -m pytest -v'
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build --build-arg APP_REVISION="jenkins-${BUILD_NUMBER}-$(git rev-parse HEAD)" -t "$IMAGE" .
                '''
            }
        }

        stage('Image Publishing') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG=$(mktemp -d)
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT

                        printf '%s' "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push "$IMAGE"
                    '''
                }
            }
        }

        stage('Container Verification') {
            steps {
                sh 'docker run --rm "$IMAGE" python -m pytest -v'
            }
        }

        stage('Azure Deployment') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'azure-jenkins-credentials',
                        usernameVariable: 'AZURE_CLIENT_ID',
                        passwordVariable: 'AZURE_CLIENT_SECRET'
                    )
                ]) {
                    sh '''
                        set +x
                        docker run --rm -e AZURE_CLIENT_ID -e AZURE_CLIENT_SECRET -e AZURE_TENANT_ID -e AZURE_SUBSCRIPTION_ID -e IMAGE mcr.microsoft.com/azure-cli:azurelinux3.0 bash -c '
                            set -e
                            az login --service-principal --username "$AZURE_CLIENT_ID" --password "$AZURE_CLIENT_SECRET" --tenant "$AZURE_TENANT_ID" --output none
                            az account set --subscription "$AZURE_SUBSCRIPTION_ID"
                            az webapp config container set -g student-portal-amna_group -n student-portal-amna --container-image-name "$IMAGE" --container-registry-url https://index.docker.io --output none
                            az webapp restart -g student-portal-amna_group -n student-portal-amna
                        '
                    '''
                }
            }
        }

        stage('Azure Verification') {
            steps {
                sh '''
                    expected="jenkins-${BUILD_NUMBER}-$(git rev-parse HEAD)"

                    for attempt in $(seq 1 30); do
                        if response=$(curl -fsS --max-time 10 "$APP_URL/health"); then
                            if printf '%s' "$response" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d); sys.exit(0 if d.get("status")=="healthy" and d.get("revision")==sys.argv[1] else 1)' "$expected"; then
                                echo "Jenkins Azure deployment verified successfully"
                                exit 0
                            fi
                        fi
                        sleep 10
                    done
                    exit 1
                '''
            }
        }
    }

    post {
        success {
            echo 'Application successfully built, tested, published and deployed to Azure.'
        }
        failure {
            echo 'Pipeline failed. Check console logs.'
        }
    }
}
