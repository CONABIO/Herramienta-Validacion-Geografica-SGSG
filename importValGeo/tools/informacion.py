# -*- coding: utf-8 -*-

from PyQt5 import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtSql import *
from PyQt5.QtWidgets import *
from qgis.gui import *
from qgis.core import *
from qgis.utils import *
from datetime import *
from xlwt import *
from math import *
from datetime import *
from xlwt import *
from qgis.gui import QgsMessageBar

import os

import math
import os.path
import imp
import sys
import psycopg2
import time
import webbrowser
import itertools
import shutil, os

ui_informacion, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'textoInformativo.ui'))
currentPath = os.path.dirname(__file__)

sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/tools'))
from conabio.importValGeo.tools.funjson import *

class dialogInformacion(QtWidgets.QDialog, ui_informacion):
    def __init__(self, iface, parent , tipoVal):
        super(dialogInformacion, self).__init__(parent)
        self.iface = iface
        self.parent = parent
        self.canvas = self.iface.mapCanvas()
        self.setupUi(self)
        
        self.icono.setPixmap(QPixmap(os.path.dirname(__file__) + "/icon.png").scaledToWidth(85))
        self.icono.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.icono.setAlignment(Qt.AlignCenter)
        self.icono.setAlignment(Qt.AlignVCenter)

        self.tipoVal = tipoVal
        self.limpiaMensaje()
        self.data = jsonEntrada()
        self.informacion()
        self.buttonClose.clicked.connect(self.close)


    def informacion (self):
        for clave in self.data["textoInformativo"][0]["datos"]:
            if clave == self.tipoVal:
                self.complemento.setText("Validación " + self.data["textoInformativo"][0]["datos"][self.tipoVal][0])
                self.textBrowser.clearHistory()
                self.textBrowser.setText(self.data["textoInformativo"][0]["datos"][self.tipoVal][1])
                break

    def limpiaMensaje (self):
        self.label.clear()
        self.label.setText("Plugin de validación de registros SNIB")
        self.complemento.clear()

    
    def close(self):
        self.limpiaMensaje()
        self.done(1)