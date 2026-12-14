// Runs at every Jenkins start: admin user, credentials and the cats-vs-dogs pipeline job.
import jenkins.model.Jenkins
import hudson.security.*
import hudson.plugins.git.*
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import com.cloudbees.plugins.credentials.*
import com.cloudbees.plugins.credentials.domains.Domain
import com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl
import org.jenkinsci.plugins.plaincredentials.impl.FileCredentialsImpl

def j = Jenkins.get()

// local admin account; the password comes from the container environment
def realm = new HudsonPrivateSecurityRealm(false)
realm.createAccount('admin', System.getenv('JENKINS_ADMIN_PASSWORD') ?: 'change-me')
j.setSecurityRealm(realm)
def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
strategy.setAllowAnonymousRead(false)
j.setAuthorizationStrategy(strategy)
j.setNumExecutors(2)

def store = SystemCredentialsProvider.getInstance().getStore()
def replace = { id, cred ->
  def old = CredentialsProvider.lookupCredentials(com.cloudbees.plugins.credentials.common.StandardCredentials, j).find { it.id == id }
  if (old) store.removeCredentials(Domain.global(), old)
  store.addCredentials(Domain.global(), cred)
}

// kubeconfig of the jenkins-deployer ServiceAccount, mounted read-only into the container
def kc = new File('/run/secrets/cats-dogs-kubeconfig')
if (kc.exists()) {
  replace('cats-dogs-kubeconfig', new FileCredentialsImpl(CredentialsScope.GLOBAL, 'cats-dogs-kubeconfig',
      'kubeconfig for ServiceAccount cats-dogs-jenkins/jenkins-deployer', 'kubeconfig', SecretBytes.fromBytes(kc.bytes)))
}

// Docker Hub access token, passed in through the environment (never stored in Git)
def token = System.getenv('DOCKERHUB_TOKEN')
if (token) {
  replace('dockerhub', new UsernamePasswordCredentialsImpl(CredentialsScope.GLOBAL, 'dockerhub',
      'Docker Hub access token for samuelshine', 'samuelshine', token))
}

if (j.getItem('cats-vs-dogs') == null) {
  def scm = new GitSCM(GitSCM.createRepoList('https://github.com/samuelshine/devops-ete.git', null),
                       [new BranchSpec('*/main')], null, null, [])
  def job = j.createProject(WorkflowJob, 'cats-vs-dogs')
  job.setDefinition(new CpsScmFlowDefinition(scm, 'Jenkinsfile'))
  job.setDescription('Cats vs Dogs: build, test, publish to Docker Hub, deploy to Kubernetes')
}
j.save()
