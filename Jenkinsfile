pipeline {
  agent any
  environment {
    IMAGE      = 'ai-devops'
    TAG        = "${env.BUILD_NUMBER}"
    KUBECONFIG = '/var/lib/jenkins/.kube/config'
  }
  stages {
    stage('Lint and Test') {
      steps {
        sh '''
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -q -r requirements.txt
          ruff check .
          python -m pytest -q
        '''
      }
    }
    stage('Build image') {
      steps {
        sh 'docker build -t $IMAGE:$TAG .'
      }
    }
    stage('Deploy to kind') {
      steps {
        sh '''
          kind load docker-image $IMAGE:$TAG --name ai-devops
          kubectl apply -f k8s/
          kubectl set image deployment/summarizer app=$IMAGE:$TAG
          kubectl rollout status deployment/summarizer --timeout=90s
        '''
      }
    }
  }
}
