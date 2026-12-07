let
    Source = Csv.Document(Web.Contents("https://raw.githubusercontent.com/krishkal-crypto/Data-Analytics-Portfolio/main/healthcare/data/public-mart.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Mart = Table.TransformColumnTypes(Headers, {{"period", type text}, {"segment", type text}, {"reported_measures", Int64.Type}, {"above_expected", Int64.Type}, {"hospitals", Int64.Type}, {"state_rank", Int64.Type}, {"median_ratio", type number}, {"above_expected_pct", type number}}, "en-US")
in
    Mart
