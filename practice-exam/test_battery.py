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

        def it_does_not_recharge_past_capacity():
            b = Battery(100)
            b.drain(10)
            assert b.recharge(50) is True
            assert b.getCharge() == 100

        def it_refuses_to_recharge_a_full_battery():
            b = Battery(100)
            assert b.recharge(10) is False
            assert b.getCharge() == 100

        def it_refuses_to_recharge_zero_or_negative():
            b = Battery(100)
            b.drain(50)
            assert b.recharge(0) is False
            assert b.recharge(-5) is False
            assert b.getCharge() == 50

        def it_drains():
            b = Battery(100)
            assert b.drain(30) is True
            assert b.getCharge() == 70

        def it_does_not_drain_below_zero():
            b = Battery(100)
            assert b.drain(150) is True
            assert b.getCharge() == 0

        def it_refuses_to_drain_an_empty_battery():
            b = Battery(100)
            b.drain(100)
            assert b.drain(10) is False
            assert b.getCharge() == 0

        def it_refuses_to_drain_zero_or_negative():
            b = Battery(100)
            assert b.drain(0) is False
            assert b.drain(-5) is False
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

        def it_does_not_notify_recharge_when_full(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.recharge(10)
            monitor.notify_recharge.assert_not_called()

        def it_does_not_notify_drain_when_empty(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(100)
            monitor.notify_drain.reset_mock()
            b.drain(10)
            monitor.notify_drain.assert_not_called()

        def it_does_not_notify_on_invalid_amounts(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(0)
            b.drain(-5)
            b.recharge(0)
            b.recharge(-5)
            monitor.notify_drain.assert_not_called()
            monitor.notify_recharge.assert_not_called()

        def it_notifies_with_the_capped_charge(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(10)
            b.recharge(50)
            monitor.notify_recharge.assert_called_once_with(100)