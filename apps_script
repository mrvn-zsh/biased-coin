// Google Apps Script that receives each game from the website and saves it in the Google Sheet.
// LETSGOOOO :)
// Two tabs are filled:
//  games : one row per game (summary)
//  flips : one row per coin flip (same columns as the CSV files of game.py, plus player info)


const SHEET_ID = "13m-6VdOXreaJgAh5Icqtcg_LmTxYMBEiW7BjjkjsEAo";

const GAMES_HEADER = ["timestamp", "game_id", "player", "field", "attempt", "flips", "final"];
const FLIPS_HEADER = ["game_id", "player", "field", "attempt", "flip", "money_before", "bet", "side", "result", "money_after"];

function doPost(e) {
  // only one request at a time writes in the sheet (100 players can finish at the same moment)
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const data = JSON.parse(e.postData.contents);
    const ss = SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActiveSpreadsheet();
    const games = getSheet(ss, "games", GAMES_HEADER);
    const flips = getSheet(ss, "flips", FLIPS_HEADER);

    // basic checks, the data comes from the internet
    const gameId = String(data.game_id).slice(0, 40);
    const player = String(data.player).slice(0, 30);
    const field = String(data.field).slice(0, 30);
    const attempt = Number(data.attempt) || 1;
    const rows = Array.isArray(data.rows) ? data.rows.slice(0, 100) : [];
    if (rows.length === 0) {
      return answer({ ok: false, error: "no flips" });
    }

    games.appendRow([new Date(), gameId, player, field, attempt, rows.length, Number(data.final)]);

    const fRows = rows.map(function (r) {
      return [gameId, player, field, attempt, Number(r.flip), Number(r.money_before), Number(r.bet),
              r.side === "t" ? "t" : "h", r.result === "t" ? "t" : "h", Number(r.money_after)];
    });
    flips.getRange(flips.getLastRow() + 1, 1, fRows.length, FLIPS_HEADER.length).setValues(fRows);

    return answer({ ok: true });
  } catch (err) {
    return answer({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

// opening the URL in a browser just says it works
function doGet() {
  return answer({ ok: true, message: "The biased coin game endpoint is running." });
}

function getSheet(ss, name, header) {
  let sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(header);
  }
  return sheet;
}

function answer(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
