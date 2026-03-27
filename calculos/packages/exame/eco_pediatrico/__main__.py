from calculos import EcoPediatrico


def main(args):
    eco_pediatrico = EcoPediatrico(args)
    return {
        "body": eco_pediatrico.montar(),
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
    }
