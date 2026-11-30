#!/usr/bin/env python
"""
Offline tests for gdex_client.py (no network access required).
"""

import os
import sys
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from gdex_api_client import gdex_client as gc


def test_validate_dsid():
    assert gc.validate_dsid('d083002') == 'd083002'
    for bad in ('083.2', 'ds083.2', 'd08300'):
        try:
            gc.validate_dsid(bad)
        except ValueError:
            continue
        raise AssertionError(bad + ' should be rejected')


def test_read_control_file_string():
    params = gc.read_control_file('# comment\ndataset=d083002\n\nnote=a=b\n')
    assert params == {'dataset': 'd083002', 'note': 'a=b'}


def test_api_request_urls_and_methods():
    cases = [
        (lambda: gc.get_summary('d083002'), 'get', 'summary/d083002'),
        (lambda: gc.get_status('1234567'), 'get', 'status/1234567'),
        (lambda: gc.get_status(), 'get', 'status/ALL'),
        (lambda: gc.get_filelist('1234567'), 'get', 'get_req_files/1234567'),
        (lambda: gc.globus_download('1234567'), 'get', 'request/1234567-globus_download'),
        (lambda: gc.purge_request('1234567'), 'delete', 'purge/1234567'),
        (lambda: gc.submit_json({'dataset': 'd083002'}), 'post', 'submit/'),
    ]
    for call, method, endpoint in cases:
        with mock.patch.object(gc, 'get_authentication', return_value='TOK'), \
                mock.patch.object(gc.requests, 'request') as req:
            req.return_value.status_code = 200
            req.return_value.json.return_value = {'ok': True}
            assert call() == {'ok': True}
            args = req.call_args[0]
            assert args == (method, gc.BASE_URL + endpoint + '?token=TOK'), args


if __name__ == '__main__':
    test_validate_dsid()
    test_read_control_file_string()
    test_api_request_urls_and_methods()
    print('All tests successful')
