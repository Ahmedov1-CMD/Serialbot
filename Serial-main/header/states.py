from aiogram import Router, types
from aiogram.fsm.context import FSMContext

from database.CRUD import create_state, create_serial
from keyboard.button import cancel_button
from keyboard.inline import admin_inline
from state.state import StateAdd

router = Router()




@router.message(StateAdd.name)
async def state_add_name(message: types.Message, state: FSMContext):
    if not message.text == '❌ Bekor qilish':
        await state.clear()
        states = create_state(message.text)
        if not states:
            await message.answer('Davlat muvofaqiyatli saqlandi!', reply_markup=cancel_button())
            await state.set_state(StateAdd.name)
            await message.answer('Davlat nomini yuboring!')
        else:
            await state.set_state(StateAdd.name)
            await message.answer('Bu Davlat mavjud ekan. Boshqa yuboring!')
    else:
        await state.clear()
        await message.answer('siz adminsiz', reply_markup=admin_inline())