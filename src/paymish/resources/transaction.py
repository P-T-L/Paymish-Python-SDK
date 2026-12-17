from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict, TypeGuard
from urllib.parse import urlencode

from ..client import HttpClient

EntityId = str | int


class GetTransactionDocumentsParams(TypedDict):
    businessId: EntityId
    limit: int
    page: int
    reference: NotRequired[str]
    transactionReference: NotRequired[str]
    pageId: NotRequired[str]
    status: NotRequired[str]
    channel: NotRequired[str]
    amount: NotRequired[str | int | float]
    search: NotRequired[str]


class TransactionWithCardPayload(TypedDict):
    businessId: EntityId
    customerId: EntityId
    planId: EntityId
    channel: str
    amount: int | float
    cardNumber: str | int
    expiryYear: str | int
    expiryMonth: str | int
    cvv: str | int
    ipAddress: NotRequired[str]
    fees: NotRequired[int | float]
    message: NotRequired[str]
    isLive: NotRequired[bool]


class NdDetailsPayload(TypedDict, total=False):
    mandateReference: str
    accountNumber: str
    bankCode: str


class TransactionWithNddPayload(TypedDict):
    businessId: EntityId
    customerId: EntityId
    planId: EntityId
    channel: str
    amount: int | float
    ndd: NdDetailsPayload | dict[str, Any]
    ipAddress: NotRequired[str]
    fees: NotRequired[int | float]
    message: NotRequired[str]
    isLive: NotRequired[bool]


class TransactionWithQrPayload(TypedDict):
    businessId: EntityId
    customerId: EntityId
    planId: EntityId
    channel: str
    amount: int | float
    mch_no: str
    sub_mch_no: str
    ipAddress: NotRequired[str]
    fees: NotRequired[int | float]
    message: NotRequired[str]
    isLive: NotRequired[bool]


class GetBankListParams(TypedDict, total=False):
    isLive: bool | str


class TransactionWithBankPayload(TypedDict):
    businessId: EntityId
    customerId: EntityId
    channel: str
    amount: int | float
    AccountNumber: str
    DestinationInstitutionCode: str
    pageId: NotRequired[EntityId]
    orderId: NotRequired[EntityId]
    ipAddress: NotRequired[str]
    fees: NotRequired[int | float]
    message: NotRequired[str]
    location: NotRequired[str]
    isLive: NotRequired[bool]


class VerifyBankDetailsPayload(TypedDict):
    DestinationInstitutionCode: str
    AccountNumber: str
    isLive: NotRequired[bool]


class TransactionWithUssdPayload(TypedDict):
    businessId: EntityId
    customerId: EntityId
    channel: str
    amount: int | float
    pageId: NotRequired[EntityId]
    orderId: NotRequired[EntityId]
    ipAddress: NotRequired[str]
    fees: NotRequired[int | float]
    message: NotRequired[str]
    location: NotRequired[str]
    isLive: NotRequired[bool]


class VerifyUssdTransactionPayload(TypedDict):
    ussdTransactionId: str
    isLive: NotRequired[bool]


class RefundTransactionPayload(TypedDict):
    transactionRef: str
    amount: int | float


class GetRefundListParams(TypedDict):
    businessId: EntityId
    limit: int
    page: int
    status: NotRequired[str]
    amount: NotRequired[int | float]
    filterAmount: NotRequired[str]
    from_: NotRequired[str]
    refundRefId: NotRequired[str]
    to: NotRequired[str]


class GetRefundDetailsParams(TypedDict, total=False):
    businessId: EntityId
    reference: str
    refundId: str


class GetRefundByReferenceParams(TypedDict):
    businessId: EntityId
    reference: str


class VerifyAccountPayload(TypedDict):
    bankCode: str
    accountNumber: str


class GetDebitAccountsParams(TypedDict, total=False):
    isLive: bool | str


class GetScheduledTransactionsParams(TypedDict):
    scheduleId: str
    isLive: NotRequired[bool | str]


class TransactionRecord(TypedDict, total=False):
    id: EntityId
    reference: str
    transactionReference: str
    businessId: EntityId
    customerId: EntityId
    amount: int | float
    channel: str
    status: str


class BankListItem(TypedDict, total=False):
    code: str
    name: str
    institutionCode: str


class BankVerificationResult(TypedDict, total=False):
    accountName: str
    accountNumber: str
    destinationInstitutionCode: str


class AccountVerificationResult(TypedDict, total=False):
    accountName: str
    accountNumber: str
    bankCode: str


class RefundRecord(TypedDict, total=False):
    id: EntityId
    refundId: str
    refundRefId: str
    transactionRef: str
    reference: str
    businessId: EntityId
    amount: int | float
    status: str


class DebitAccountRecord(TypedDict, total=False):
    id: EntityId
    accountNumber: str
    accountName: str
    balance: int | float
    currency: str


class ScheduledTransactionRecord(TypedDict, total=False):
    id: EntityId
    scheduleId: str
    status: str
    amount: int | float


def _is_valid_entity_id(value: Any) -> TypeGuard[EntityId]:
    """Return True if value is a non-None, non-bool, non-blank entity identifier."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _is_valid_scalar_or_id(value: Any) -> bool:
    """Return True if value is a non-None, non-bool, non-blank string or int."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _encode_query(
    params: Mapping[str, Any] | None,
    key_aliases: Mapping[str, str] | None = None,
) -> str:
    """Serialize non-None, non-empty query parameters."""
    if not isinstance(params, Mapping) or not params:
        return ""

    aliases = key_aliases or {}
    query_pairs: list[tuple[str, str]] = []

    for key, value in params.items():
        if value is None or value == "":
            continue
        wire_key = aliases.get(key, key)
        if isinstance(value, bool):
            query_pairs.append((wire_key, "true" if value else "false"))
        else:
            query_pairs.append((wire_key, str(value)))

    return urlencode(query_pairs)


class Transaction:
    """Transaction initiation, verification, refunds, and lookup endpoints."""

    _BASE_TX_ENDPOINT = "/api/transaction-service/external/v1"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _tx_url(self, path: str, params: Mapping[str, Any] | None = None) -> str:
        base = f"{self._BASE_TX_ENDPOINT}/{path.lstrip('/')}"
        query_string = _encode_query(params, key_aliases={"from_": "from"})
        return f"{base}?{query_string}" if query_string else base

    def get_documents(
        self,
        params: GetTransactionDocumentsParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of transaction documents with filters.

        GET /api/transaction-service/external/v1/list
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_entity_id(params.get("businessId"))
            or not _is_valid_number(params.get("limit"))
            or not _is_valid_number(params.get("page"))
        ):
            raise ValueError(
                "Invalid parameters: 'businessId', 'limit', and 'page' are required to retrieve "
                "transaction documents."
            )

        endpoint = self._tx_url("list", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def transaction_with_card(
        self,
        payload: TransactionWithCardPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initiate a transaction with a card.

        POST /api/transaction-service/external/v1/transaction-with-card
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_entity_id(payload.get("businessId"))
            or not _is_valid_entity_id(payload.get("customerId"))
            or not _is_valid_entity_id(payload.get("planId"))
            or not payload.get("channel")
            or not _is_valid_number(payload.get("amount"))
            or not _is_valid_scalar_or_id(payload.get("cardNumber"))
            or not _is_valid_scalar_or_id(payload.get("expiryYear"))
            or not _is_valid_scalar_or_id(payload.get("expiryMonth"))
            or not _is_valid_scalar_or_id(payload.get("cvv"))
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'customerId', 'planId', 'channel', 'amount', "
                "'cardNumber', 'expiryYear', 'expiryMonth', and 'cvv' are required."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-card"),
            body=dict(payload),
            options=options,
        )

    def transaction_with_ndd(
        self,
        payload: TransactionWithNddPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a transaction with NDD (Direct Debit).

        POST /api/transaction-service/external/v1/transaction-with-ndd
        """
        ndd = payload.get("ndd") if isinstance(payload, Mapping) else None
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_entity_id(payload.get("businessId"))
            or not _is_valid_entity_id(payload.get("customerId"))
            or not _is_valid_entity_id(payload.get("planId"))
            or not payload.get("channel")
            or not _is_valid_number(payload.get("amount"))
            or not isinstance(ndd, Mapping)
            or not ndd
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'customerId', 'planId', 'channel', 'amount', "
                "and 'ndd' are required."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-ndd"),
            body=dict(payload),
            options=options,
        )

    def transaction_with_qr(
        self,
        payload: TransactionWithQrPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initiate a transaction with a QR code.

        POST /api/transaction-service/external/v1/transaction-with-qr
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_entity_id(payload.get("businessId"))
            or not _is_valid_entity_id(payload.get("customerId"))
            or not _is_valid_entity_id(payload.get("planId"))
            or not payload.get("channel")
            or not _is_valid_number(payload.get("amount"))
            or not payload.get("mch_no")
            or not payload.get("sub_mch_no")
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'customerId', 'planId', 'channel', 'amount', "
                "'mch_no', and 'sub_mch_no' are required."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-qr"),
            body=dict(payload),
            options=options,
        )

    def get_bank_list(
        self,
        params: GetBankListParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve the list of banks.

        GET /api/transaction-service/external/v1/bank-list
        """
        endpoint = self._tx_url("bank-list", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def transaction_with_bank(
        self,
        payload: TransactionWithBankPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a transaction with a bank.

        POST /api/transaction-service/external/v1/transaction-with-bank
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_entity_id(payload.get("businessId"))
            or not _is_valid_entity_id(payload.get("customerId"))
            or not payload.get("channel")
            or not _is_valid_number(payload.get("amount"))
            or not payload.get("AccountNumber")
            or not payload.get("DestinationInstitutionCode")
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'customerId', 'channel', 'amount', "
                "'AccountNumber', and 'DestinationInstitutionCode' are required."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-bank"),
            body=dict(payload),
            options=options,
        )

    def verify_bank_details(
        self,
        payload: VerifyBankDetailsPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Verify bank details (account number and destination institution code).

        POST /api/transaction-service/external/v1/bank-verify
        """
        if (
            not isinstance(payload, Mapping)
            or not payload.get("DestinationInstitutionCode")
            or not payload.get("AccountNumber")
        ):
            raise ValueError(
                "Invalid payload: 'DestinationInstitutionCode' and 'AccountNumber' are required to "
                "verify bank details."
            )

        return self._client.request(
            "POST",
            self._tx_url("bank-verify"),
            body=dict(payload),
            options=options,
        )

    def transaction_with_ussd(
        self,
        payload: TransactionWithUssdPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a transaction with USSD.

        POST /api/transaction-service/external/v1/transaction-with-ussd
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_entity_id(payload.get("businessId"))
            or not _is_valid_entity_id(payload.get("customerId"))
            or not payload.get("channel")
            or not _is_valid_number(payload.get("amount"))
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'customerId', 'channel', and 'amount' are required."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-ussd"),
            body=dict(payload),
            options=options,
        )

    def verify_ussd_transaction(
        self,
        payload: VerifyUssdTransactionPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Verify a transaction initiated with USSD.

        POST /api/transaction-service/external/v1/transaction-with-ussd-verify
        """
        if not isinstance(payload, Mapping) or not payload.get("ussdTransactionId"):
            raise ValueError(
                "Invalid payload: 'ussdTransactionId' is required to verify a USSD transaction."
            )

        return self._client.request(
            "POST",
            self._tx_url("transaction-with-ussd-verify"),
            body=dict(payload),
            options=options,
        )

    def refund_transaction(
        self,
        payload: RefundTransactionPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Refund a transaction by transaction reference.

        POST /api/transaction-service/external/v1/refund-transaction
        """
        if (
            not isinstance(payload, Mapping)
            or not payload.get("transactionRef")
            or not _is_valid_number(payload.get("amount"))
        ):
            raise ValueError(
                "Invalid payload: 'transactionRef' and 'amount' are required to refund a "
                "transaction."
            )

        return self._client.request(
            "POST",
            self._tx_url("refund-transaction"),
            body=dict(payload),
            options=options,
        )

    def get_refund_list(
        self,
        params: GetRefundListParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of refunds with required and optional filters.

        GET /api/transaction-service/external/v1/refund-list
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_entity_id(params.get("businessId"))
            or not _is_valid_number(params.get("limit"))
            or not _is_valid_number(params.get("page"))
        ):
            raise ValueError(
                "Invalid parameters: 'businessId', 'limit', and 'page' are required to retrieve "
                "the refund list."
            )

        endpoint = self._tx_url("refund-list", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_refund_details(
        self,
        params: GetRefundDetailsParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve refund details by business ID and either reference or refund ID.

        GET /api/transaction-service/external/v1/refund-details
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_entity_id(params.get("businessId"))
            or (not params.get("reference") and not params.get("refundId"))
        ):
            raise ValueError(
                "Invalid parameters: 'businessId' and either 'reference' or 'refundId' are "
                "required to retrieve refund details."
            )

        endpoint = self._tx_url("refund-details", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_refund_by_reference(
        self,
        params: GetRefundByReferenceParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve refund details by business ID and refund reference.

        GET /api/transaction-service/external/v1/refund-by-reference
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_entity_id(params.get("businessId"))
            or not params.get("reference")
        ):
            raise ValueError(
                "Invalid parameters: 'businessId' and 'reference' are required to retrieve refund "
                "details by reference."
            )

        endpoint = self._tx_url("refund-by-reference", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def verify_account(
        self,
        payload: VerifyAccountPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Verify an account (e.g. for card refund or account resolution).

        POST /api/transaction-service/external/v1/verify-account
        """
        if (
            not isinstance(payload, Mapping)
            or not payload.get("bankCode")
            or not payload.get("accountNumber")
        ):
            raise ValueError(
                "Invalid payload: 'bankCode' and 'accountNumber' are required to verify an account."
            )

        return self._client.request(
            "POST",
            self._tx_url("verify-account"),
            body=dict(payload),
            options=options,
        )

    def get_debit_accounts(
        self,
        params: GetDebitAccountsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve debit accounts with balances.

        GET /api/transaction-service/external/v1/debit-accounts
        """
        endpoint = self._tx_url("debit-accounts", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_scheduled_transactions(
        self,
        params: GetScheduledTransactionsParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve scheduled transactions.

        GET /api/transaction-service/external/v1/scheduled-transactions
        """
        if not isinstance(params, Mapping) or not params.get("scheduleId"):
            raise ValueError(
                "Invalid parameters: 'scheduleId' is required to retrieve scheduled transactions."
            )

        endpoint = self._tx_url("scheduled-transactions", params)
        return self._client.request("GET", endpoint, body=None, options=options)
