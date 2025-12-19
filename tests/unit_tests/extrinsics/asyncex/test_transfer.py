import pytest

from bittensor.core.extrinsics.asyncex import transfer as async_transfer
from bittensor.core.types import ExtrinsicResponse
from bittensor.utils.balance import Balance


@pytest.mark.asyncio
async def test_transfer_extrinsic_success(subtensor, fake_wallet, mocker):
    """Tests successful transfer."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(15)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=10000,
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=1
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=2
    )
    mocked_compose_call = mocker.patch.object(subtensor, "compose_call")
    mocked_sign_and_send_extrinsic = mocker.patch.object(
        subtensor, "sign_and_send_extrinsic", return_value=ExtrinsicResponse(True, "")
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    assert mocked_get_chain_head.call_count == 2
    mocked_get_balance.assert_called_with(
        fake_wallet.coldkeypub.ss58_address,
    )
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    mocked_sign_and_send_extrinsic.assert_awaited_once_with(
        call=mocked_compose_call.return_value,
        wallet=fake_wallet,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        period=None,
        raise_error=False,
    )
    assert result.success is True


@pytest.mark.asyncio
async def test_transfer_extrinsic_call_successful_with_failed_response(
    subtensor, fake_wallet, mocker
):
    """Tests successful transfer call is successful with failed response."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(15)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=10000,
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=1
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=2
    )
    mocked_compose_call = mocker.patch.object(subtensor, "compose_call")
    mocked_sign_and_send_extrinsic = mocker.patch.object(
        subtensor, "sign_and_send_extrinsic", return_value=ExtrinsicResponse(False, "")
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()
    mocked_get_balance.assert_called_with(
        fake_wallet.coldkeypub.ss58_address,
        block_hash=mocked_get_chain_head.return_value,
    )
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    mocked_sign_and_send_extrinsic.assert_awaited_once_with(
        call=mocked_compose_call.return_value,
        wallet=fake_wallet,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        period=None,
        raise_error=False,
    )
    assert result.success is False


@pytest.mark.asyncio
async def test_transfer_extrinsic_insufficient_balance(subtensor, fake_wallet, mocker):
    """Tests transfer when balance is insufficient."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(5000)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=1000,  # Insufficient balance
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=1
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=2
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()
    mocked_get_balance.assert_called_once_with(
        fake_wallet.coldkeypub.ss58_address,
        block_hash=mocked_get_chain_head.return_value,
    )
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    assert result.success is False
    assert "Not enough balance" in result.message


@pytest.mark.asyncio
async def test_transfer_extrinsic_insufficient_balance_for_fee(subtensor, fake_wallet, mocker):
    """Tests transfer when balance is sufficient for amount but insufficient for fee."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(1000)
    transfer_fee = Balance(100)
    existential_deposit = Balance(1)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    # Balance is exactly amount, but not enough for amount + fee + existential_deposit
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=fake_amount,  # Balance equals amount, but insufficient for fee
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=existential_deposit
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=transfer_fee
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()
    mocked_get_balance.assert_called_once_with(
        fake_wallet.coldkeypub.ss58_address,
        block_hash=mocked_get_chain_head.return_value,
    )
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    assert result.success is False
    assert "Not enough balance" in result.message


@pytest.mark.asyncio
async def test_transfer_extrinsic_insufficient_balance_for_fee_keep_alive_false(
    subtensor, fake_wallet, mocker
):
    """Tests transfer when balance is sufficient for amount but insufficient for fee (keep_alive=False)."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(1000)
    transfer_fee = Balance(100)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    # Balance is exactly amount, but not enough for amount + fee
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=fake_amount,  # Balance equals amount, but insufficient for fee
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=Balance(1)
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=transfer_fee
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=False,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()
    mocked_get_balance.assert_called_once_with(
        fake_wallet.coldkeypub.ss58_address,
        block_hash=mocked_get_chain_head.return_value,
    )
    # In async version, get_existential_deposit is called in parallel, then set to 0 if keep_alive=False
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    assert result.success is False
    assert "Not enough balance" in result.message


@pytest.mark.asyncio
async def test_transfer_extrinsic_insufficient_balance_transfer_all(subtensor, fake_wallet, mocker):
    """Tests transfer_all when balance after fee is less than existential deposit."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    transfer_fee = Balance(100)
    existential_deposit = Balance(50)
    # Balance is less than fee + existential_deposit
    balance = Balance(120)  # fee (100) + existential (50) = 150, but we have 120

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    mocked_get_balance = mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=balance,
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=existential_deposit
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=transfer_fee
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=None,
        transfer_all=True,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()
    mocked_get_balance.assert_called_once_with(
        fake_wallet.coldkeypub.ss58_address,
        block_hash=mocked_get_chain_head.return_value,
    )
    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    assert result.success is False
    assert "Not enough balance to transfer all stake" in result.message


@pytest.mark.asyncio
async def test_transfer_extrinsic_invalid_destination(subtensor, fake_wallet, mocker):
    """Tests transfer with invalid destination address."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "invalid_address"
    fake_amount = Balance(15)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=False,
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    assert result.success is False


@pytest.mark.asyncio
async def test_transfer_extrinsic_unlock_key_false(subtensor, fake_wallet, mocker):
    """Tests transfer failed unlock_key."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "invalid_address"
    fake_amount = Balance(15)

    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=False, message="Unlocked"),
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=False,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=True,
    )

    # Asserts
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    assert result.success is False


@pytest.mark.asyncio
async def test_transfer_extrinsic_keep_alive_false_and_transfer_all_true(
    subtensor, fake_wallet, mocker
):
    """Tests transfer with keep_alive flag set to False and transfer_all flag set to True."""
    # Preps
    fake_wallet.coldkeypub.ss58_address = "fake_ss58_address"
    fake_destination = "valid_ss58_address"
    fake_amount = Balance(15)

    mocked_is_valid_address = mocker.patch.object(
        async_transfer,
        "is_valid_bittensor_address_or_public_key",
        return_value=True,
    )
    mocked_unlock_key = mocker.patch.object(
        async_transfer.ExtrinsicResponse,
        "unlock_wallet",
        return_value=ExtrinsicResponse(success=True, message="Unlocked"),
    )
    mocked_get_chain_head = mocker.patch.object(
        subtensor.substrate, "get_chain_head", return_value="some_block_hash"
    )
    mocker.patch.object(
        subtensor,
        "get_balance",
        return_value=1,
    )
    mocked_get_existential_deposit = mocker.patch.object(
        subtensor, "get_existential_deposit", return_value=1
    )
    subtensor.get_transfer_fee = mocker.patch.object(
        subtensor, "get_transfer_fee", return_value=2
    )
    mocked_compose_call = mocker.patch.object(subtensor, "compose_call")
    mocked_sign_and_send_extrinsic = mocker.patch.object(
        subtensor, "sign_and_send_extrinsic", return_value=ExtrinsicResponse(True, "")
    )

    # Call
    result = await async_transfer.transfer_extrinsic(
        subtensor=subtensor,
        wallet=fake_wallet,
        destination_ss58=fake_destination,
        amount=fake_amount,
        transfer_all=True,
        wait_for_inclusion=True,
        wait_for_finalization=True,
        keep_alive=False,
    )

    # Asserts
    mocked_is_valid_address.assert_called_once_with(fake_destination)
    mocked_unlock_key.assert_called_once_with(fake_wallet, False)
    mocked_get_chain_head.assert_called_once()

    mocked_get_existential_deposit.assert_called_once_with(
        block_hash=mocked_get_chain_head.return_value
    )
    assert mocked_compose_call.call_count == 0
    assert mocked_sign_and_send_extrinsic.call_count == 0
    assert result.success is False
