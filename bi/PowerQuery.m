// Create a text parameter DataFolder, with a trailing slash/backslash.
// Function query named LoadCsv. All columns stay text until explicitly typed.
(filename as text) as table =>
let
    Bytes = File.Contents(DataFolder & filename),
    Csv = Csv.Document(Bytes, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Csv, [PromoteAllScalars=true]),
    AsText = Table.TransformColumnTypes(Headers, List.Transform(Table.ColumnNames(Headers), each {_, type text}))
in AsText

// Separate query named fact_hospital_performance:
// let
//   Raw = LoadCsv("fact_hospital_performance.csv"),
//   Typed = Table.TransformColumns(Raw, {
//      {"value", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(_, "en-US"), type nullable number},
//      {"source_row", each Number.FromText(_, "en-US"), Int64.Type}
//   })
// in Typed
// Apply the same nullable-number conversion to fact_benchmark[value].
// Keep ccn, all IDs and raw_value as text. Never replace null/error with zero.
