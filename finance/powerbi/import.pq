let
    Source = Csv.Document(Web.Contents("https://raw.githubusercontent.com/krishkal-crypto/Data-Analytics-Portfolio/main/finance/data/public-mart.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Mart = Table.TransformColumnTypes(Headers, {{"period", type date}, {"segment", type text}, {"assets_kusd", Int64.Type}, {"deposits_kusd", Int64.Type}, {"loans_kusd", Int64.Type}, {"quarter_income_kusd", Int64.Type}, {"banks", Int64.Type}, {"banks_with_quarter_income", Int64.Type}, {"loan_to_deposit_pct", type number}, {"asset_growth_pct", type number}}, "en-US")
in
    Mart
