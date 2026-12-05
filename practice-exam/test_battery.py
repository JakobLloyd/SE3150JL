import pytest
from battery import Battery
from external_monitor import ExternalMonitor

def describe_test_battery():
    def describe_initializer():
        def it_gets_created_with_capacity():
            b = Battery(100)
            assert b.getCapacity() == 100

        def it_gets_created_with_a_charge():
            b = Battery(100)
            assert b.getCharge() == 100

    def describe_get_battery_functionality():
        def it_reports_capacity_when_charged():
            b = Battery(100)
            assert b.getCapacity() == 100

        def it_reports_capacity_when_empty():
            b = Battery(100)
            b.drain(100)
            assert b.getCapacity() == 100

        def it_recharges():
            b = Battery(100)
            b.drain(50)
            assert b.getCharge() == 50

            b.recharge(50)
            assert b.getCharge() == 100

    def describe_monitor_interaction():
        def it_calls_notify_on_recharge(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            monitor.notify_recharge.return_value = None
            b = Battery(100, monitor)
            b.drain(50)
            b.recharge(30)
            monitor.notify_recharge.assert_called_once_with(80)

        def it_calls_notify_on_drain(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            monitor.notify_drain.return_value = None
            b = Battery(100, monitor)
            b.drain(50)
            monitor.notify_drain.assert_called_once_with(50)