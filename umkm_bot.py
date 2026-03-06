import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# Setup logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# States untuk conversation
JUMLAH, NAMA, ALAMAT, KONFIRMASI = range(4)

# Data produk UMKM (contoh)
PRODUK_LIST = {
    '1': {'nama': 'Kue Kering', 'harga': 50000},
    '2': {'nama': 'Keripik Singkong', 'harga': 25000},
    '3': {'nama': 'Sambal Homemade', 'harga': 35000},
    '4': {'nama': 'Kopi Bubuk', 'harga': 45000},
}

# Data pesanan sementara
pesanan_temp = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /start"""
    await update.message.reply_text(
        '🏪 Selamat datang di UMKM Bot!\n\n'
        'Kami menyediakan berbagai produk lokal berkualitas.\n\n'
        '📋 Menu yang tersedia:\n'
        '/produk - Lihat daftar produk\n'
        '/pesan - Pesan produk\n'
        '/info - Informasi UMKM\n'
        '/kontak - Hubungi kami\n'
        '/help - Bantuan'
    )

async def produk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /produk"""
    produk_text = '📦 Daftar Produk Kami:\n\n'
    for key, produk in PRODUK_LIST.items():
        produk_text += f"{key}. {produk['nama']} - Rp {produk['harga']:,}\n"
    produk_text += '\n💡 Untuk memesan, gunakan /pesan'
    
    await update.message.reply_text(produk_text)

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /info"""
    await update.message.reply_text(
        'ℹ️ Tentang Kami:\n\n'
        'UMKM Bot adalah layanan pemesanan produk lokal.\n'
        'Kami menyediakan produk berkualitas dari UMKM lokal.\n\n'
        '⏰ Jam Operasional: 08.00 - 20.00 WIB\n'
        '📍 Lokasi: [Alamat UMKM]\n'
        '🚚 Pengiriman: Area [Kota]'
    )

async def kontak(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /kontak"""
    await update.message.reply_text(
        '📞 Hubungi Kami:\n\n'
        '📱 WhatsApp: [nomor_telepon]\n'
        '📧 Email: [email]\n'
        '📍 Alamat: [alamat_lengkap]'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /help"""
    await update.message.reply_text(
        '❓ Bantuan:\n\n'
        '/start - Mulai bot\n'
        '/produk - Lihat daftar produk\n'
        '/pesan - Mulai pemesanan\n'
        '/info - Informasi UMKM\n'
        '/kontak - Hubungi kami\n'
        '/cancel - Batalkan pesanan\n\n'
        '💡 Cara memesan:\n'
        '1. Ketik /pesan\n'
        '2. Pilih nomor produk\n'
        '3. Masukkan jumlah\n'
        '4. Isi nama dan alamat\n'
        '5. Konfirmasi pesanan'
    )

async def pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /pesan"""
    produk_text = '🛒 Pilih produk yang ingin dipesan:\n\n'
    for key, produk in PRODUK_LIST.items():
        produk_text += f"{key}. {produk['nama']} - Rp {produk['harga']:,}\n"
    produk_text += '\nKetik nomor produk (contoh: 1)'
    
    await update.message.reply_text(produk_text)
    return JUMLAH

async def jumlah_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk input nomor produk dan jumlah"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    # Jika belum ada produk, berarti ini input nomor produk
    if user_id not in pesanan_temp or 'produk' not in pesanan_temp[user_id]:
        if text in PRODUK_LIST:
            pesanan_temp[user_id] = {'produk': text}
            produk = PRODUK_LIST[text]
            
            await update.message.reply_text(
                f"✅ Anda memilih: {produk['nama']}\n"
                f"💰 Harga: Rp {produk['harga']:,}\n\n"
                f"Berapa jumlah yang ingin dipesan?"
            )
            return JUMLAH
        else:
            await update.message.reply_text(
                '❌ Nomor produk tidak valid. Silakan pilih nomor yang tersedia (1-4):'
            )
            return JUMLAH
    
    # Jika sudah ada produk, berarti ini input jumlah
    try:
        jumlah = int(text)
        if jumlah <= 0:
            raise ValueError
        
        pesanan_temp[user_id]['jumlah'] = jumlah
        await update.message.reply_text('Silakan masukkan nama Anda:')
        return NAMA
    except ValueError:
        await update.message.reply_text('❌ Jumlah tidak valid. Masukkan angka yang benar:')
        return JUMLAH

async def nama_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk input nama"""
    user_id = update.effective_user.id
    pesanan_temp[user_id]['nama'] = update.message.text
    
    await update.message.reply_text('Silakan masukkan alamat pengiriman:')
    return ALAMAT

async def alamat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk input alamat"""
    user_id = update.effective_user.id
    pesanan_temp[user_id]['alamat'] = update.message.text
    
    # Tampilkan konfirmasi
    data = pesanan_temp[user_id]
    produk = PRODUK_LIST[data['produk']]
    total = produk['harga'] * data['jumlah']
    
    konfirmasi_text = (
        '📋 Konfirmasi Pesanan:\n\n'
        f"👤 Nama: {data['nama']}\n"
        f"📦 Produk: {produk['nama']}\n"
        f"🔢 Jumlah: {data['jumlah']}\n"
        f"💰 Harga Satuan: Rp {produk['harga']:,}\n"
        f"💵 Total: Rp {total:,}\n"
        f"📍 Alamat: {data['alamat']}\n\n"
        'Apakah data sudah benar? (ketik: ya/tidak)'
    )
    
    await update.message.reply_text(konfirmasi_text)
    return KONFIRMASI

async def konfirmasi_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk konfirmasi pesanan"""
    text = update.message.text.lower()
    user_id = update.effective_user.id
    
    if text == 'ya' or text == 'y':
        data = pesanan_temp[user_id]
        produk = PRODUK_LIST[data['produk']]
        total = produk['harga'] * data['jumlah']
        
        # Simpan pesanan (dalam implementasi nyata, simpan ke database)
        logger.info(f"Pesanan baru dari {data['nama']}: {produk['nama']} x{data['jumlah']}")
        
        await update.message.reply_text(
            '✅ Pesanan berhasil!\n\n'
            f"Nomor Pesanan: #{user_id}{data['produk']}\n"
            f"Total: Rp {total:,}\n\n"
            'Kami akan segera menghubungi Anda untuk konfirmasi pembayaran.\n'
            'Terima kasih telah berbelanja! 🙏\n\n'
            'Gunakan /start untuk kembali ke menu'
        )
        
        # Hapus data temporary
        del pesanan_temp[user_id]
        return ConversationHandler.END
    
    else:
        await update.message.reply_text(
            '❌ Pesanan dibatalkan.\n\n'
            'Gunakan /start untuk kembali ke menu'
        )
        
        if user_id in pesanan_temp:
            del pesanan_temp[user_id]
        return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk membatalkan conversation"""
    user_id = update.effective_user.id
    if user_id in pesanan_temp:
        del pesanan_temp[user_id]
    
    await update.message.reply_text(
        '❌ Pesanan dibatalkan.\n\n'
        'Gunakan /start untuk kembali ke menu'
    )
    return ConversationHandler.END

def main():
    """Fungsi utama untuk menjalankan bot"""
    # Ganti dengan token bot Anda dari @BotFather
    TOKEN = '8716863961:AAEK0eFmM6IFoJ-2Ja1AhIGG79tB1FKieCk'
    
    # Buat application
    application = Application.builder().token(TOKEN).build()
    
    # Handler untuk command biasa (tanpa conversation)
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('produk', produk))
    application.add_handler(CommandHandler('info', info))
    application.add_handler(CommandHandler('kontak', kontak))
    application.add_handler(CommandHandler('help', help_command))
    
    # Setup conversation handler untuk pemesanan
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('pesan', pesan)],
        states={
            JUMLAH: [MessageHandler(filters.TEXT & ~filters.COMMAND, jumlah_handler)],
            NAMA: [MessageHandler(filters.TEXT & ~filters.COMMAND, nama_handler)],
            ALAMAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, alamat_handler)],
            KONFIRMASI: [MessageHandler(filters.TEXT & ~filters.COMMAND, konfirmasi_handler)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    application.add_handler(conv_handler)
    
    # Jalankan bot
    logger.info('Bot UMKM dimulai...')
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
