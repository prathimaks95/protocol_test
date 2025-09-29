import pytest
import platform
import os
import json
import sys
from datetime import datetime
import logging

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

from lib.common.lib_common import generate_random_string, read_config, run_remote_command
from lib.nfs.lib_enablecoredump_RHEL7 import AbrtSetupTestUtil

# handler = logging.StreamHandler(sys.stdout)
# handler.setLevel(logging.INFO)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logging.getLogger('paramiko.transport').setLevel(logging.ERROR)

@pytest.fixture(scope='session')
def create_run_log(request):
    config = read_config('../../config.ini')
    hostname1 = config.get('Credentials', 'hostname')
    username1 = config.get('Credentials', 'username')
    password1 = config.get('Credentials', 'password')

    # Create a log directory if it doesn't exist
    log_dir = 'log/ces-s3-runlogs-'+datetime.now().strftime("%d-%m-%y-%H-%M") + \
        '-'+generate_random_string(4)
    os.makedirs(log_dir, exist_ok=True)

    # Create a run log file
    run_log_file = os.path.join(
        log_dir, f'run_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    with open(run_log_file, 'w') as log:
        log.write(f"Run started at: {datetime.now()}\n")
        # log.write(f"\n\n{'='*20} {request.node.name} {'='*20}\n")
        # out, err = capfd.readouterr()
        # log.write(out)

    # Create a system configuration file
    system_config_file = os.path.join(log_dir, 'cluster_configuration.txt')
    with open(system_config_file, 'w') as config_file:
        config_file.write("########## Cluster Configuration ##########\n\n")
        cmd = "/usr/lpp/mmfs/bin/mmlscluster"
        result = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd)
        config_file.write("mmlscluster : \n"+result+"\n\n")

        cmd = "/usr/lpp/mmfs/bin/mmlscluster --ces"
        result = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd)
        config_file.write("mmlscluster --ces: \n"+result+"\n\n")

        cmd = "/usr/lpp/mmfs/bin/mmdiag --version"
        result = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd)
        config_file.write("mmdiag --version: \n"+result+"\n\n")

        cmd = "rpm -qa |grep noobaa"
        result = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd)
        cmd1 = "rpm -qi "+result
        result1 = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd1)
        config_file.write("Noobaa RPM Information: \n"+result1+"\n\n")
        
        cmd = "rpm -qa |grep mms3"
        result = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd)
        cmd1 = "rpm -qi "+result
        result1 = run_remote_command(
            hostname=hostname1, username=username1, password=password1, cmd=cmd1)
        config_file.write("MMS3 RPM Information: \n"+result1+"\n\n")

    @pytest.fixture(autouse=True)
    def capture_stdout(request, capfd):
        # Capture stdout for each test and append to a run log
        with open(run_log_file, 'w') as log:
            log.write(f"\n\n{'='*20} {request.node.name} {'='*20}\n")
            out, err = capfd.readouterr()
            log.write(out)

    # Cleanup function to be called after the tests

    def cleanup():
        with open(run_log_file, 'a') as log:
            log.write(f"Run ended at: {datetime.now()}\n")
        print('\n\n\n########################################################\nLogs for the latest run are available in '+log_dir+' folder')

    request.addfinalizer(cleanup)

@pytest.fixture(scope='session')
def nfs_setup(request):
    config = read_config('../../config.ini')
    hostname1 = config.get('Credentials', 'hostname')
    username1 = config.get('Credentials', 'username')
    password1 = config.get('Credentials', 'password')
    
    # Run the mmlscluster command
    print("Running mmlscluster --version...")
    cmd = "mmlscluster --ces"
    result = run_remote_command(
        hostname=hostname1, username=username1, password=password1, cmd=cmd)
    print("Output of mmlscluster --version:\n" + result)

    # Run the uname command
    print("Running uname...")
    cmd = "mmdsh -N all uname -a"
    result = run_remote_command(
        hostname=hostname1, username=username1, password=password1, cmd=cmd)
    print("Output of uname -a:\n" + result)

    # check nfs rpms present in the cluster
    print("check nfs rpms present in the cluster...")
    cmd = "mmdsh -N all rpm -qa | grep ganesha"
    result = run_remote_command(
        hostname=hostname1, username=username1, password=password1, cmd=cmd)
    print("Output of nfs rpms present --version:\n" + result)

    # check scale version
    print("check scale version...")
    cmd = "mmdsh -N all mmdiag --version"
    result = run_remote_command(
        hostname=hostname1, username=username1, password=password1, cmd=cmd)
    print("check scale version:\n" + result)

    # check scale version
    print("check OS version...")
    cmd = "mmdsh -N all cat /etc/os-release;"
    result = run_remote_command(
        hostname=hostname1, username=username1, password=password1, cmd=cmd)
    print("check OS version:\n" + result)

    # Cleanup function for NFS tests
    def cleanup():
        print("\n\n---------------------------- Captured stdout setup -----------------------------")
        print("Run ended at: " + str(datetime.now()))

    request.addfinalizer(cleanup)

@pytest.fixture(scope="session")
def configure_coredump(request):
    """
    Fixture to configure ABRT for coredump collection.
    """
    logger.info("Setting up coredump collection for the test session...")
    
    config = read_config('config.ini')
    server_hostname = config.get('Credentials', 'hostname')
    username = config.get('Credentials', 'username')
    password = config.get('Credentials', 'password')
    
    os_vesion_cluster=lib_nfs.get_os_version_server(self.cluster_ssh, self.log_extra_cluster)
    if os_vesion_cluster=='8.10' :
        try:
            abrt_configurator = lib_enablecoredump_RHEL7.AbrtSetupTestUtil(server_hostname, username, password)
            abrt_configurator.configure_abrt()
            logger.info("Coredump configuration completed successfully.")
        except Exception as e:
            pytest.exit(f"Failed to configure coredumps: {e}")