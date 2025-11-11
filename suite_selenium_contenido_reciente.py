import unittest


def suite():
    loader = unittest.TestLoader()
    tests = [
        loader.loadTestsFromName("test_selenium_login_contenido_reciente"),
        loader.loadTestsFromName("test_selenium_metricas_contenido_reciente"),
        loader.loadTestsFromName("test_selenium_orden_contenido_reciente"),
        loader.loadTestsFromName("test_selenium_estados_tipos_contenido_reciente"),
    ]
    return unittest.TestSuite(tests)


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())