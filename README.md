THIS IS TEST FRAMEWORK FOR ALL PTOTOCOLS
[root@machine]# tree
.
└── protocol_test
    ├── config.ini
    ├── conftest.py
    ├── lib
    │   ├── common
    │   │   └── lib_common.py
    │   ├── nfs
    │   ├── s3
    │   │   ├── lib_api.py
    │   │   └── lib_mms3.py
    │   └── smb
    ├── protocol
    │   ├── nfs
    │   ├── s3
    │   │   ├── test_mms3_accounts.py
    │   │   ├── test_mms3_buckets.py
    │   │   ├── test_mms3_config.py
    │   │   └── test_s3api.py
    │   └── smb
    └── README.md
