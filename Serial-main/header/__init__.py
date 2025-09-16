from aiogram import Router

from header.admin import router as admin
from header.start import router as start
from header.states import router as states
from header.callback import router as callback
from header.order import router as order

router = Router()

router.include_router(admin)
router.include_router(start)
router.include_router(states)
router.include_router(callback)
router.include_router(order)
