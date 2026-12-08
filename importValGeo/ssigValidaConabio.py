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
from PyQt5 import uic
from qgis.utils import spatialite_connect
from console import console
from qgis.core import QgsProject

import os
import importlib
import math
import time as time_module 
import sys
import psycopg2
import webbrowser
import json
import itertools
import shutil
import re
import xlrd
import csv
#import functools
import sqlite3 as sqlite
import subprocess

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'valida_dialog_base.ui'))
currentPath = os.path.dirname(__file__)
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/tools'))

from importSHP.import_shp import *


from conabio.importValGeo.tools.funjson import *
from conabio.importValGeo.tools.funval import *
from conabio.importValGeo.tools.funspatial import *
from conabio.importValGeo.tools.funclasifica import *
# # from conabio.importValGeo.tools.informacion import *


class ssigDialogValida(QtWidgets.QDialog, FORM_CLASS):
    def __init__(self, iface, parent , path_dir):
        super(ssigDialogValida, self).__init__(parent)
        self.iface = iface
        self.parent = parent
        self.canvas = self.iface.mapCanvas()
        self.setupUi(self)

        self.pathDir = path_dir
        self.formato = jsonEntrada()
        self.camposLlenado()
        self.database = unicode(path_dir) + "/herramientas/dbsnib2026.sqlite"
        self.conn = ""
        self.cur = ""

        self.connectionMemory(False)
        self.progressBarTotal.setValue(0)

        self.cboxEntrada.currentIndexChanged.connect(self.formatoEntrada)

        self.radiovalmex.toggled.connect(self.valMex)
        self.radiovalsfyca.toggled.connect(self.valSFyCA)
        self.radiovalsinpem.toggled.connect(self.valSinPEM)
        self.btnValidar.clicked.connect(self.TipoValida)

    def camposLlenado( self ):

        qtCampos = [self.cboxEntrada ]
        jsonDatos = ["datosEntrada" ]
        cboxLlenado( qtCampos , jsonDatos , self.tabWidgetTipo.currentIndex())

        self.tblDatos = qtDatosTitulo(self.formato["valdiv"][0]["nomColumns"] , int(3) , self.listMap , 460 , 210)
        self.tblDatos.setColumnWidth(0,100)
        self.tblDatos.setColumnWidth(1,205)
        self.tblDatos.setColumnWidth(2,150)

    def connectionMemory(self , isChecked):

        if (isChecked == False):
            conn = sqlite.connect(self.database)
            cur = conn.cursor()
            conn.commit()

            self.conn = conn
            self.conn.enable_load_extension(True)
            self.conn.execute('SELECT load_extension("mod_spatialite")')   
            self.conn.execute('SELECT InitSpatialMetaData(1);') 
            self.cur = cur

    def close(self):
        self.done(1)

    def executeQuery (self, conn , cursor,query,params=(),commit=False):
        
        data=[]

        try:
            cursor.execute(query,params)
            if (cursor.description is not None):
                data = [row for row in cursor]
                conn.commit()

        except sqlite.OperationalError as Msg:
            conn.rollback()
            mensajeTexto ("\n%s" %Msg , "Error de consulta")

        return data

    def formatoEntrada( self ):

        idEntrada = self.cboxEntrada.itemData(self.cboxEntrada.currentIndex())
        nameEntrada = self.cboxEntrada.currentText()
        

        if(idEntrada != "0") and (self.tabWidgetTipo.currentIndex() == 0):

            self.executeQuery (self.conn , self.cur , unicode(self.formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpe")))
            self.executeQuery (self.conn , self.cur , unicode(self.formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem")))
            self.conn.commit()

            if(idEntrada == "shp"):
                comp = dialogSHP(self.iface , self.conn , self.cur , self)
                comp.show()
                comp.exec_()

                inputNameTbl , rowCount , self.tipoValDB  = comp.retornaDatos()
                #print(self.tipoValDB)
                if(inputNameTbl != None) and (rowCount != 0):

                    funval.validar_carpeta("C:/Temp")
                    self.msjFinal(inputNameTbl , rowCount)
                    self.cboxSeguimiento.setText("C:/Temp/"+str(inputNameTbl))
                else:
                    self.cboxEntrada.setCurrentIndex(0)

    def limpiaTabla(self ):

        while self.tblDatos.rowCount() > 0:
            self.tblDatos.removeRow(0)

    def listMapas(self , pais, posicion): 

        self.tipos_data = self.formato["valdiv"][0]["tipos"][posicion]
        self.categorias = ["terrestre"]
        rows = -1

        self.valtipoSNIB = pais;
        self.valPosicion = posicion;
    
        for categoria in self.categorias:
            for tipo_mapa in self.tipos_data.get(categoria, []):
                rows += 1
                self.tblDatos.insertRow(rows)
                tipo_mapa["selec"] = True

                if self.radiovalsinpem.isChecked():
                    # Agregar datos a las columnas
                    qtDatosLabel(rows, 0, self.tblDatos, tipo_mapa["cveMapa"])
                    qtDatosLabel(rows, 1, self.tblDatos, "Validación a los mapas de México, sfyca y otros países")
                    qtDatosLabel(rows, 2, self.tblDatos, "")
                    break
                else:
                    # Agregar datos a las columnas
                    qtDatosLabel(rows, 0, self.tblDatos, tipo_mapa["cveMapa"])
                    qtDatosLabel(rows, 1, self.tblDatos, tipo_mapa["nomMapa"])
                    qtDatosLabel(rows, 2, self.tblDatos, tipo_mapa["fuente"])
                    #self.tblDatos.selectRow(rows)            

    def msjFinal (self , inputNameTbl , rowCount):
        self.impuTabla.setText(inputNameTbl)
        msj = u"Se han guardado un total de "+ unicode(rowCount) + " registros \nde la tabla '" + unicode(inputNameTbl) + "' \n"
        mensajeTexto( msj , u"Total de datos:")

    def procesoValidar(self): 

        # print(self.valtipoSNIB , self.valPosicion) 
        # print(self.tipos_data) 

        if(self.tblDatos.rowCount() != 0):

            selected_indexes = self.tblDatos.selectedIndexes()
            claveMapas = []
            mapasActivos = []

            for index in selected_indexes:
                if index.column() == 0:
                    claveMapas.append(index.data())
            
            for categoria in self.categorias:
                for tipo_mapa in self.tipos_data.get(categoria, []):
                    if(tipo_mapa["cveMapa"] not in claveMapas):
                        tipo_mapa["selec"] = False

            for categoria in self.categorias:
                for tipo_mapa in self.tipos_data.get(categoria, []):
                    if tipo_mapa.get("selec", True):
                        mapasActivos.append(tipo_mapa["cveMapa"])


            if(len(claveMapas) == 0):
                mensajeTexto( u"Seleccione mínimo un mapa para la validación"  , u"Error")
            else:
                
                executeQuery(self.conn , self.cur , self.formato["sql"][0]["dropTable"].replace("{#param}" , unicode(self.nameBd) + "_validados"))
                executeQuery(self.conn , self.cur , self.formato["sql"][0]["dropTable"].replace("{#param}" , "valsimple"))
                self.conn.commit()

                #print(self.formato["sql"][0]["dropTable"].replace("{#param}" , unicode(self.nameBd) + "_validados"))
                #self.validaDatos(qtCampos , mapasActivos, self.espacio)

                for casoval in self.formato["valdiv"][0]["casoval"]:

                    #if (casoval == "Caso 1"):
                        
                        continua = funspatial.insertDataSpatial(self.conn , self.cur , self.nameBd , "validacionpem" ,  casoval)
                        if(continua == True):
                            
                            if casoval in  ("Caso 1"):
                                #print("Valida datos del " , casoval)
                                funclasifica.validacionPEM (self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)

                            elif casoval in  ("Caso 2"):
                                funclasifica.validacionPE (self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)

                            elif casoval in  ("Caso 3"):
                                funclasifica.validacionP (self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)

                            elif casoval in  ("Caso 4"):
                                funclasifica.validacionPEMNulos (self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)

                            #if casoval != "Caso 4":
                            
                            funspatial.intersectMasActual(self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)
                            funspatial.novalmex(self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)
                            funspatial.marinaCostera(self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)
                            funspatial.codificacion(self.conn , self.cur , self.database , self.nameBd , self.pathDir , casoval , mapasActivos , self.valtipoSNIB , self.formato , float(self.inputBuffer.displayText()) , self.progressBarTotal , self.valPosicion)
                            funspatial.validados(self.conn , self.cur ,  self.nameBd , self.canvas, casoval)

                for layer in QgsProject.instance().mapLayers().values():
                    QgsProject.instance().removeMapLayers([layer.id()])
                self.canvas.refresh()
                self.progressBarTotal.setValue(100)

    def TipoValida(self): 

        if (self.tabWidgetTipo.currentIndex() == 0):
            start = time_module.perf_counter()
            self.nameBd = unicode(self.impuTabla.displayText())
            self.procesoValidar()
            funspatial.addCapaFinal(self.iface, self.conn , self.cur  , self.database , self.nameBd )
            end = time_module.perf_counter()
            final = end - start 
            tiempoTodo = tiempo (final)
            funval.fin_tiempo()
            mensajeTexto(tiempoTodo , u"Ejecución del programa")


    def valMex(self):

        self.limpiaTabla()
        self.listMapas( u"Mexico" , 0)

    def valSFyCA(self):
        
        self.limpiaTabla()
        self.listMapas( u"SFyCA" , 1)

    def valSinPEM(self):
        self.limpiaTabla()
        self.listMapas( u"Mexico" , 0)
