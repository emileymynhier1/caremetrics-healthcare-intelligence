// LoadCsv. DataFolder is a text parameter ending in a directory separator.
(file as text, schema as list, expectedRows as number) as table =>
let
    Input = Csv.Document(File.Contents(DataFolder & file), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Names = List.Transform(schema, each _{0}),
    Checked = if Table.ColumnNames(Headers) <> Names then error "Header drift" else Headers,
    Nullable = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Names),
    Typed = Table.TransformColumnTypes(Nullable, schema, "en-US"),
    Verified = if Table.RowCount(Typed) <> expectedRows then error "Unexpected row count"
               else if not Table.IsEmpty(Table.SelectRowsWithErrors(Typed)) then error "Check source types"
               else Typed
in
    Verified
