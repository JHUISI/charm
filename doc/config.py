# Paths used by autoschemes.py (run from the doc/ directory).
#
# autoschemes.py generates one stub .rst per module under source/<dir>/ and rewrites the
# toctree between ".. begin_<name>" / ".. end_<name>" markers. Commit what it generates.

skip_list  = ['pk_fre_ccv11']
charm_path = "../charm"
toolbox_path = charm_path + "/toolbox"
zkp_path = charm_path + "/zkp_compiler"
scheme_path = "charm/schemes" 
abenc_path = scheme_path + "/abenc"
prenc_path = scheme_path + "/prenc"
#dabenc_path = scheme_path + "/dabenc"
pkenc_path  = scheme_path + "/pkenc"
pksig_path  = scheme_path + "/pksig"
ibenc_path  = scheme_path + "/ibenc"
hibenc_path = scheme_path + "/hibenc"
commit_path = scheme_path + "/commit"
grp_path = scheme_path + "/grpsig"
latenc_path = scheme_path + "/latenc"
test_path = charm_path + "/test"

# Every scheme directory listed here gets generated stubs and a toctree entry in
# source/schemes.rst. To document a new scheme directory, add it here and add its
# path to sys.path in source/conf.py.
scheme_dirs = [scheme_path, abenc_path, pkenc_path, pksig_path,
               ibenc_path, prenc_path, hibenc_path, commit_path, grp_path, latenc_path]

# Intentionally NOT generated: documented by hand-written pages instead.
#   charm/schemes/threshold -> source/threshold.rst
#   charm/zkp_compiler      -> source/zkp_compiler.rst
#   charm/toolbox/ot        -> (no page yet)
