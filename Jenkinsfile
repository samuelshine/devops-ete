// Q2.a (alternative to GitHub Actions): the same flow on Jenkins.
// Polls GitHub every minute; a new commit on main starts the pipeline.
pipeline {
  agent any
  triggers { pollSCM('* * * * *') }
  options { timestamps(); disableConcurrentBuilds(); buildDiscarder(logRotator(numToKeepStr: '15')) }
  environment {
    IMAGE = 'docker.io/samuelshine/cats-vs-dogs'
    NS    = 'cats-dogs-jenkins'
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script {
          env.SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
          env.VERSION   = sh(script: "node -p \"require('./app/package.json').version\"", returnStdout: true).trim()
          env.TAG       = "${env.VERSION}-jenkins-${env.BUILD_NUMBER}"
        }
        echo "Building ${IMAGE}:${TAG} from ${SHORT_SHA}"
      }
    }
    stage('Build') {
      steps {
        dir('app') { sh 'npm ci --no-audit --no-fund' }
        sh 'docker build -t $IMAGE:$TAG --build-arg APP_VERSION=$TAG --build-arg GIT_SHA=$SHORT_SHA app'
      }
    }
    stage('Test') {
      steps {
        dir('app') { sh 'npm test' }
        sh '''
          docker rm -f cvd-smoke-$BUILD_NUMBER 2>/dev/null || true
          docker run -d --name cvd-smoke-$BUILD_NUMBER $IMAGE:$TAG
          for i in $(seq 1 20); do docker exec cvd-smoke-$BUILD_NUMBER wget -qO- localhost:3000/healthz && break; sleep 1; done
          docker exec cvd-smoke-$BUILD_NUMBER wget -qO- localhost:3000/api/state | grep -q "\\"version\\":\\"$TAG\\""
          echo "smoke test passed for $TAG"
        '''
      }
      post { always { sh 'docker rm -f cvd-smoke-$BUILD_NUMBER || true' } }
    }
    stage('Publish') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh '''
            export DOCKER_CONFIG=$WORKSPACE/.docker
            echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
            docker push $IMAGE:$TAG
            docker logout
          '''
        }
      }
    }
    stage('Deploy') {
      steps {
        withCredentials([file(credentialsId: 'cats-dogs-kubeconfig', variable: 'KUBECONFIG')]) {
          sh '''
            helm upgrade --install cats-vs-dogs chart/cats-vs-dogs -n $NS \
              --set image.tag=$TAG --set config.environment="jenkins" \
              --set seed.enabled=false --reuse-values --wait --timeout 3m
            kubectl -n $NS rollout status deployment/cats-vs-dogs
            kubectl -n $NS get deploy cats-vs-dogs -o wide
          '''
        }
      }
    }
    stage('Verify') {
      steps {
        withCredentials([file(credentialsId: 'cats-dogs-kubeconfig', variable: 'KUBECONFIG')]) {
          sh '''
            kubectl -n $NS run verify-$BUILD_NUMBER --rm -i --restart=Never --image=curlimages/curl -q -- \
              curl -s http://cats-vs-dogs/api/state | grep -o "\\"version\\":\\"$TAG\\""
          '''
        }
      }
    }
  }
  post {
    success { echo "Deployed ${IMAGE}:${TAG} to namespace ${NS}" }
    always  { sh 'docker image rm $IMAGE:$TAG || true' }
  }
}
