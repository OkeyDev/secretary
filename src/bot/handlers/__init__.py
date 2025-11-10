from aiogram import Router

from . import redirect, start

router = Router()


router.include_routers(start.router, redirect.router)
