from django.core.management.base import BaseCommand
from haixun.services.xml.generator import XMLGenerator
from haixun.services.access.generator import AccessGenerator
from optimization.models.optimization import Optimization as OptimizationModel
from haixun.tasks.baropt import BarOpt as BarOptTask
from haixun.utils.bdferreteria import BDFerreteria
from celery import shared_task
from pywinauto import Application, mouse, keyboard
from pywinauto.findwindows import ElementNotFoundError
import time
import ctypes
from redis import Redis
import threading
import logging
from threading import Thread
from pywinauto import Desktop
import os
import shutil
from haixun.utils.edges import EdgesUtil
redis = Redis()

class Command(BaseCommand):
    help = 'Ejecuta la aplicacion BarOpt.exe de Haixun para optimizar'

    def handle(self, *args, **kwargs):
        pass