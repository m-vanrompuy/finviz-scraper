/**
 * FinViz Ticker Importer
 * ----------------------
 * Leest finviz_tickers.csv uit je Google Drive en plakt
 * de tickers in de juiste tabbladen van je sheet.
 *
 * HOE GEBRUIKEN:
 * 1. Open je Google Sheet "Top Gainers/Losers"
 * 2. Klik op Extensies > Apps Script
 * 3. Plak deze code erin en sla op
 * 4. Upload finviz_tickers.csv naar je Google Drive (hoofdmap)
 * 5. Klik op Run > importTickers
 * 6. Geef toestemming als Google daarom vraagt (eenmalig)
 */

function importTickers() {

  // -------------------------------------------------------
  // Stap 1: Zoek het CSV bestand in Google Drive
  // -------------------------------------------------------
  var files = DriveApp.getFilesByName("finviz_tickers.csv");

  if (!files.hasNext()) {
    SpreadsheetApp.getUi().alert(
      "Bestand niet gevonden!\n\nUpload 'finviz_tickers.csv' naar je Google Drive en probeer opnieuw."
    );
    return;
  }

  var file = files.next();

  // -------------------------------------------------------
  // Stap 2: Lees de CSV inhoud in
  // -------------------------------------------------------
  var content = file.getBlob().getDataAsString();

  var data = Utilities.parseCsv(content);

  var headers = data[0]; 

  // -------------------------------------------------------
  // Stap 3: Open de spreadsheet
  // -------------------------------------------------------
  var spreadsheet = SpreadsheetApp.getActiveSpreadsheet();

  var aantalGeschreven = 0;
  var nietGevonden = [];

  // -------------------------------------------------------
  // Stap 4: Loop over elke kolom (= elk tabblad)
  // -------------------------------------------------------
  for (var col = 0; col < headers.length; col++) {

    var tabNaam = headers[col].trim(); // bv. "1W", "1W2", ...
    var sheet = spreadsheet.getSheetByName(tabNaam);

    if (!sheet) {
      nietGevonden.push(tabNaam);
      continue;
    }

    var tickers = [];
    for (var row = 1; row < data.length; row++) {
      var ticker = data[row][col];
      if (ticker && ticker.trim() !== "") {
        tickers.push([ticker.trim()]); // 2D array: [[ticker1], [ticker2], ...]
      }
    }

    if (tickers.length === 0) continue;
    var range = sheet.getRange(3, 1, tickers.length, 1);
    range.setValues(tickers);

    aantalGeschreven++;
  }

  // -------------------------------------------------------
  // Stap 5: Toon een samenvatting
  // -------------------------------------------------------
  var bericht = "Klaar! " + aantalGeschreven + " tabbladen bijgewerkt.";

  if (nietGevonden.length > 0) {
    bericht += "\n\nTabbladen niet gevonden: " + nietGevonden.join(", ");
  }

  SpreadsheetApp.getUi().alert(bericht);
}