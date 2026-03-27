from calculos import EcoFetal


def main(args):
    eco_fetal = EcoFetal(args)
    return {
        "body": eco_fetal.montar(),
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
    }
