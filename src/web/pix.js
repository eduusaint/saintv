class PixPayload {
  constructor(key, name, city, transactionId, message) {
    this.key = key;
    this.name = name;
    this.city = city;
    this.transactionId = transactionId || "***";
    this.message = message || "";

    // IDs do Payload do PIX (EMV QRCPS MPM)
    this.ID_PAYLOAD_FORMAT_INDICATOR = "00";
    this.ID_POINT_OF_INITIATION_METHOD = "01";
    this.ID_MERCHANT_ACCOUNT_INFORMATION = "26";
    this.ID_MERCHANT_ACCOUNT_INFORMATION_GUI = "00";
    this.ID_MERCHANT_ACCOUNT_INFORMATION_KEY = "01";
    this.ID_MERCHANT_ACCOUNT_INFORMATION_DESCRIPTION = "02";
    this.ID_MERCHANT_CATEGORY_CODE = "52";
    this.ID_TRANSACTION_CURRENCY = "53";
    this.ID_TRANSACTION_AMOUNT = "54";
    this.ID_COUNTRY_CODE = "58";
    this.ID_MERCHANT_NAME = "59";
    this.ID_MERCHANT_CITY = "60";
    this.ID_ADDITIONAL_DATA_FIELD_TEMPLATE = "62";
    this.ID_ADDITIONAL_DATA_FIELD_TEMPLATE_TXID = "05";
    this.ID_CRC16 = "63";
  }

  _getValue(id, value) {
    const size = String(value.length).padStart(2, "0");
    return id + size + value;
  }

  _getMechantAccountInfo() {
    const gui = this._getValue(
      this.ID_MERCHANT_ACCOUNT_INFORMATION_GUI,
      "br.gov.bcb.pix"
    );
    const key = this._getValue(
      this.ID_MERCHANT_ACCOUNT_INFORMATION_KEY,
      this.key
    );
    const description = this.message
      ? this._getValue(
          this.ID_MERCHANT_ACCOUNT_INFORMATION_DESCRIPTION,
          this.message
        )
      : "";

    return this._getValue(
      this.ID_MERCHANT_ACCOUNT_INFORMATION,
      gui + key + description
    );
  }

  _getAdditionalDataFieldTemplate() {
    const txid = this._getValue(
      this.ID_ADDITIONAL_DATA_FIELD_TEMPLATE_TXID,
      this.transactionId
    );
    return this._getValue(this.ID_ADDITIONAL_DATA_FIELD_TEMPLATE, txid);
  }

  getPayload(amount) {
    const amt = amount.toFixed(2);
    
    let payload =
      this._getValue(this.ID_PAYLOAD_FORMAT_INDICATOR, "01") +
      this._getValue(this.ID_POINT_OF_INITIATION_METHOD, "12") +
      this._getMechantAccountInfo() +
      this._getValue(this.ID_MERCHANT_CATEGORY_CODE, "0000") +
      this._getValue(this.ID_TRANSACTION_CURRENCY, "986") +
      this._getValue(this.ID_TRANSACTION_AMOUNT, amt) +
      this._getValue(this.ID_COUNTRY_CODE, "BR") +
      this._getValue(this.ID_MERCHANT_NAME, this.name) +
      this._getValue(this.ID_MERCHANT_CITY, this.city) +
      this._getAdditionalDataFieldTemplate();

    return payload + this._getCRC16(payload);
  }

  _getCRC16(payload) {
    // Adiciona o ID do CRC16 com length 04 no final para calcular
    payload += this.ID_CRC16 + "04";

    let polinomio = 0x1021;
    let resultado = 0xffff;

    if (payload.length > 0) {
      for (let offset = 0; offset < payload.length; offset++) {
        resultado ^= payload.charCodeAt(offset) << 8;
        for (let bitwise = 0; bitwise < 8; bitwise++) {
          if ((resultado <<= 1) & 0x10000) resultado ^= polinomio;
          resultado &= 0xffff;
        }
      }
    }

    return this.ID_CRC16 + "04" + resultado.toString(16).toUpperCase().padStart(4, "0");
  }
}
